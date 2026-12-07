"""Meridio's character (R106, 25/10/2026): who he is and how he speaks, in one text for every model he talks
through, the local one and Claude, so that he is the same whoever answers; the presentation he makes the first
time his bubble opens and the line that greets an empty conversation.

The instructions are the same at every round and for every question, so that a provider reads them from its
cache (llama-server's prompt cache, Claude's prompt caching): what changes, the phase open and the selection,
goes with the question (context.question). English for the model, which follows instructions best in it; he
answers in the program's language, with the phrases of that language as examples (Language.phrases in
i18n.LANGUAGES). No Qt."""

from __future__ import annotations

from meridiana.i18n import _

def presentation(name: str = "Meridio") -> str:
    """What he says the first time his bubble opens: who he is, what he does and does not, where he thinks."""
    return _("Hi, I am {name}, Meridiana's assistant. I read your project (the checks, the results, the rules) and "
             "answer with the sources; when a figure comes from an assumption, I tell you. I change nothing by "
             "myself: I propose, you apply with a click, and Ctrl+Z undoes it. I think with the local model on this "
             "PC; with a cloud provider only if you configure it and agree. Where shall we start?").format(name=name)


def greeting(name: str = "Meridio") -> str:
    """The line of an empty conversation, after the first time: he is there."""
    return _("{name} here. Ask me about the project.").format(name=name)


def system(name: str = "Meridio", lang: str = "it", *, profile_id: str = "it") -> str:
    from meridiana.app.profiles import registry
    return registry.get(profile_id).assistant_system(name, lang)


def __getattr__(name):
    if name == "SYSTEM":
        from meridiana.app.profiles import registry
        return registry.get("it").assistant_template()
    raise AttributeError(name)
