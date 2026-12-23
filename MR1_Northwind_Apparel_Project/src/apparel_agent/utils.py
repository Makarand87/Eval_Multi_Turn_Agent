"""Tracing helpers for the Northwind agent."""

from dataclasses import replace

from apparel_agent.tools.tool_registry import ToolSpec


def instrument_tool(tracer, spec: ToolSpec) -> ToolSpec:
    """Wrap a tool so its inputs and result appear in the current Phoenix trace.

    Args:
        tracer: Tracer registered for the caller's Phoenix project.
        spec: Registered tool with its callable and model-facing input schema.
    """
    return replace(spec, func=tracer.tool(spec.func, name=spec.name))
