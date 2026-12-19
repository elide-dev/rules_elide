# SPDX-License-Identifier: Apache-2.0
"""Public command-line aspects."""

load("//elide/rules:reports.bzl", _elide_check_aspect = "elide_check_aspect")
load("//elide/rules:site.bzl", _elide_docs_aspect = "elide_docs_aspect")

elide_check_aspect = _elide_check_aspect
elide_docs_aspect = _elide_docs_aspect
