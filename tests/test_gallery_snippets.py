"""The snippet on a gallery page has to be the call that page really is.

Every card and every component page shows `build_snippet` output for the user
to copy. The entry name is the callable for every family but gridora, whose
133 pages are all one `GridLoader` picked by `variant`; rendering
`dlc.gridora.orbit(...)` there shipped 133 pages of code that raises
AttributeError. So run every snippet.
"""
import gallery


def test_every_snippet_runs():
    namespace = {}
    for family, name in gallery.CATALOG:
        values = gallery.sent_values(
            family, name,
            gallery.default_values(
                family, name,
                gallery.configurable_props(family, name, gallery.COMPONENT_LOOKUP[(family, name)]),
            ),
        )
        snippet = gallery.build_snippet(family, name, values)
        exec(snippet, namespace)  # noqa: S102 - the snippet is ours, and must run


def test_ascii_reveal_snippets_run_and_are_black_formatted():
    """The wrapper page builds its own snippets; they get the same two checks."""
    import black

    import dash_loading_components as dlc

    snippets = [gallery.skeleton_snippet()] + [
        gallery.ascii_reveal_snippet(preset, duration, mascot)
        for preset in dlc.ascii_reveal.PRESETS
        for duration in ("fast", "cinematic")
        for mascot in (None, *dlc.ascii_reveal.MASCOTS)
    ]
    for snippet in snippets:
        mode = black.Mode(line_length=gallery.SNIPPET_LINE_LENGTH)
        assert black.format_str(snippet, mode=mode) == snippet
        exec(snippet, {})  # noqa: S102 - the snippet is ours, and must run
