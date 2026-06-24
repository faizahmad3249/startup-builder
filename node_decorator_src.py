def node(
    node_like: definitions.NodeLike | None = None,
    *,
    name: str | None = None,
    rerun_on_resume: bool | None = None,
    retry_config: RetryConfig | None = None,
    timeout: float | None = None,
    parallel_worker: bool = False,
    auth_config: AuthConfig | None = None,
) -> Any:
  """Decorator or function to wrap a NodeLike in a node or override its properties.

  This can be used as a decorator on a function:
  @node
  async def my_func(): ...

  @node()
  async def my_func2(): ...

  @node(name='my_node', rerun_on_resume=True)
  async def my_func3(): ...

  Or as a function on a NodeLike:
  my_node = node(my_func, name='other_name')

  Args:
    node_like: The item to be wrapped as a node. Can be a BaseNode, BaseAgent,
      BaseTool, or callable.
    name: If provided, overrides the name of the wrapped node.
    rerun_on_resume: If provided, overrides the rerun_on_resume property of the
      wrapped node.
    retry_config: If provided, overrides the retry_config property of the
      wrapped node.
    timeout: If provided, overrides the timeout property of the wrapped node.
    parallel_worker: If True, wraps the node in a _ParallelWorker.
    auth_config: If provided, the framework requests user authentication
      before running the node. Requires rerun_on_resume=True.

  Returns:
    If used as a decorator factory (@node() or @node(...)), returns a decorator.
    If used as a decorator (@node) or function (node(node_like, ...)), returns
    a BaseNode instance.
  """

  def wrapper(
      func: T,
  ) -> function_node.FunctionNode | parallel_worker_lib._ParallelWorker:
    built_node = function_node.FunctionNode(
        func=func,
        name=name,
        rerun_on_resume=rerun_on_resume
        if rerun_on_resume is not None
        else False,
        retry_config=retry_config,
        timeout=timeout,
        auth_config=auth_config,
    )
    if parallel_worker:
      return parallel_worker_lib._ParallelWorker(node=built_node)
    return built_node

  if node_like is None:
    # If no node_like is provided, return a decorator factory.
    return wrapper  # type: ignore
  else:
    built_node = workflow_graph_utils.build_node(
        node_like,
        name=name,
        rerun_on_resume=rerun_on_resume,
        retry_config=retry_config,
        timeout=timeout,
        auth_config=auth_config,
    )
    if parallel_worker:
      return parallel_worker_lib._ParallelWorker(node=built_node)
    return built_node
