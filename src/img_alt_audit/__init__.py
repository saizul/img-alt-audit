"""Audit image alt text in HTML files."""

from .core import Finding, Report, audit_html

__all__ = ["Finding", "Report", "audit_html"]
__version__ = "0.1.0"
