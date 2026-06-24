class Edge(BaseModel):
  """An edge in the workflow graph."""

  model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid")

  from_node: Annotated[BaseNode, SerializeAsAny()]
  """The from node."""

  to_node: Annotated[BaseNode, SerializeAsAny()]
  """The to node."""

  route: RouteValue | list[RouteValue] | None = Field(
      description=(
          "The route(s) that this edge is associated with."
          " A single value or a list of values. The edge is followed when the"
          " emitted route matches any value in the list."
      ),
      default=None,
  )
