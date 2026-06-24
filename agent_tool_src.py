class AgentTool(BaseTool):
  """A tool that wraps an agent.

  This tool allows an agent to be called as a tool within a larger application.
  The agent's input schema is used to define the tool's input parameters, and
  the agent's output is returned as the tool's result.

  Attributes:
    agent: The agent to wrap.
    skip_summarization: Whether to skip summarization of the agent output.
    include_plugins: Whether to propagate plugins from the parent runner context
      to the agent's runner. When True (default), the agent will inherit all
      plugins from its parent. Set to False to run the agent with an isolated
      plugin environment.
  """

  def __init__(
      self,
      agent: BaseAgent,
      skip_summarization: bool = False,
      *,
      include_plugins: bool = True,
      propagate_grounding_metadata: bool = False,
  ):
    self.agent = agent
    self.skip_summarization: bool = skip_summarization
    self.include_plugins = include_plugins
    self.propagate_grounding_metadata = propagate_grounding_metadata

    super().__init__(name=agent.name, description=agent.description)

  @model_validator(mode='before')
  @classmethod
  def populate_name(cls, data: Any) -> Any:
    data['name'] = data['agent'].name
    return data

  @override
  def _get_declaration(self) -> types.FunctionDeclaration:
    from ..utils.variant_utils import GoogleLLMVariant

    input_schema = _get_input_schema(self.agent)
    output_schema = _get_output_schema(self.agent)

    if input_schema:
      result = _automatic_function_calling_util.build_function_declaration(
          func=input_schema, variant=self._api_variant
      )
      # Override the description with the agent's description
      result.description = self.agent.description
    else:
      if is_feature_enabled(FeatureName.JSON_SCHEMA_FOR_FUNC_DECL):
        result = types.FunctionDeclaration(
            name=self.name,
            description=self.agent.description,
            parameters_json_schema={
                'type': 'object',
                'properties': {
                    'request': {'type': 'string'},
                },
                'required': ['request'],
            },
        )
      else:
        result = types.FunctionDeclaration(
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    'request': types.Schema(
                        type=types.Type.STRING,
                    ),
                },
                required=['request'],
            ),
            description=self.agent.description,
            name=self.name,
        )

    # Set response schema for non-GEMINI_API variants
    if self._api_variant != GoogleLLMVariant.GEMINI_API:
      # Determine response type based on agent's output schema
      if output_schema:
        # Agent has structured output schema - response is an object
        if is_feature_enabled(FeatureName.JSON_SCHEMA_FOR_FUNC_DECL):
          result.response_json_schema = {'type': 'object'}
        else:
          result.response = types.Schema(type=types.Type.OBJECT)
      else:
        # Agent returns text - response is a string
        if is_feature_enabled(FeatureName.JSON_SCHEMA_FOR_FUNC_DECL):
          result.response_json_schema = {'type': 'string'}
        else:
          result.response = types.Schema(type=types.Type.STRING)

    result.name = self.name
    return result

  @override
  async def run_async(
      self,
      *,
      args: dict[str, Any],
      tool_context: ToolContext,
  ) -> Any:
    from ..runners import Runner
    from ..sessions.in_memory_session_service import InMemorySessionService

    if self.skip_summarization:
      tool_context.actions.skip_summarization = True

    input_schema = _get_input_schema(self.agent)
    if input_schema:
      input_value = input_schema.model_validate(args)
      content = types.Content(
          role='user',
          parts=[
              types.Part.from_text(
                  text=input_value.model_dump_json(exclude_none=True)
              )
          ],
      )
    else:
      content = types.Content(
          role='user',
          parts=[types.Part.from_text(text=args['request'])],
      )
    invocation_context = tool_context._invocation_context
    parent_app_name = (
        invocation_context.app_name if invocation_context else None
    )
    child_app_name = parent_app_name or self.agent.name
    plugins = (
        tool_context._invocation_context.plugin_manager.plugins
        if self.include_plugins
        else None
    )
    runner = Runner(
        app_name=child_app_name,
        agent=self.agent,
        artifact_service=ForwardingArtifactService(tool_context),
        session_service=InMemorySessionService(),
        memory_service=InMemoryMemoryService(),
        credential_service=tool_context._invocation_context.credential_service,
        plugins=plugins,
    )
    # When plugins are inherited from the parent runner, the parent still owns
    # them; tell the sub-Runner's plugin manager to skip closing them on exit
    # so shared plugins (e.g. observability exporters) are not torn down while
    # the parent is still using them.
    if self.include_plugins:
      runner.plugin_manager.set_skip_closing_plugins(True)

    state_dict = {
        k: v
        for k, v in tool_context.state.to_dict().items()
        if not k.startswith('_adk')  # Filter out adk internal states
    }
    session = await runner.session_service.create_session(
        app_name=child_app_name,
        user_id=tool_context._invocation_context.user_id,
        state=state_dict,
    )

    last_content = None
    last_grounding_metadata = None
    async with Aclosing(
        runner.run_async(
            user_id=session.user_id, session_id=session.id, new_message=content
        )
    ) as agen:
      async for event in agen:
        # Forward state delta to parent session.
        if event.actions.state_delta:
          tool_context.state.update(event.actions.state_delta)
        if event.content:
          last_content = event.content
          last_grounding_metadata = event.grounding_metadata

    # Clean up runner resources (especially MCP sessions)
    # to avoid "Attempted to exit cancel scope in a different task" errors
    await runner.close()

    if last_content is None or last_content.parts is None:
      return ''
    parts_text = (_part_to_text(p) for p in last_content.parts if not p.thought)
    merged_text = '\n'.join(t for t in parts_text if t)
    output_schema = _get_output_schema(self.agent)
    if output_schema:
      tool_result = validate_schema(output_schema, merged_text)
    else:
      tool_result = merged_text

    if self.propagate_grounding_metadata and last_grounding_metadata:
      tool_context.state['temp:_adk_grounding_metadata'] = (
          last_grounding_metadata
      )

    return tool_result

  @override
  @classmethod
  def from_config(
      cls, config: ToolArgsConfig, config_abs_path: str
  ) -> AgentTool:
    from ..agents import config_agent_utils

    agent_tool_config = AgentToolConfig.model_validate(config.model_dump())

    agent = config_agent_utils.resolve_agent_reference(
        agent_tool_config.agent, config_abs_path
    )
    return cls(
        agent=agent,
        skip_summarization=agent_tool_config.skip_summarization,
        include_plugins=agent_tool_config.include_plugins,
    )
