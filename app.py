from pathlib import Path
import streamlit as st
from assistant import DOCS, answer

st.set_page_config(page_title="Lagune • Team assistant", page_icon="🌊")
st.html(Path(__file__).with_name("style.html"))
state = st.session_state
state.setdefault("history", [])
state.setdefault("pending", "")


def clear():
    state.history = []
    state.pending = ""


def choose(question):
    state.pending = question


with st.container(key="topbar"):
    brand, language, reset = st.columns([5, 2, 2], vertical_alignment="center")
brand.html('<div class="brand"><span>≋</span> Lagune <small>MARKET</small></div>')
lang = language.segmented_control("Language / Langue", ["EN", "FR"], default="EN", label_visibility="collapsed", width="stretch", required=True).lower()


def tr(en, fr):
    return fr if lang == "fr" else en


reset.button(tr("New chat", "Nouveau"), icon=":material/add:", on_click=clear, width="stretch")
st.divider()
if not state.history and not state.pending:
    st.html(f"""
    <section class="welcome">
    <b>● &nbsp; {tr("TEAM ASSISTANT", "ASSISTANT INTERNE")}</b>
    <h1>{tr("How can I help today?", "Comment vous aider ?")}</h1>
    <p>{tr("Ask about store policies or compare monthly results.", "Consultez les règles ou comparez les résultats mensuels.")}</p>
    </section>""")
    prompts = [
        ("local_shipping", "How long does delivery to Korhogo take?", "Quel est le délai de livraison à Korhogo ?"),
        ("assignment_return", "Can I return a phone I don’t like?", "Puis-je retourner un téléphone qui ne me plaît pas ?"),
        ("monitoring", "On-time deliveries in May and June?", "Livraisons à temps en mai et juin ?"),
        ("verified_user", "What does a tablet warranty cover?", "Que couvre la garantie d’une tablette ?"),
    ]
    with st.container(key="suggestions"):
        for i, (icon, en, fr) in enumerate(prompts):
            if i % 2 == 0:
                columns = st.columns(2)
            q = tr(en, fr)
            columns[i % 2].button(q, icon=f":material/{icon}:", on_click=choose, args=(q,), width="stretch")
    with st.expander(tr("Browse all 12 documents", "Parcourir les 12 documents"), icon=":material/library_books:"):
        name, body = st.selectbox(tr("Document", "Document"), list(DOCS[lang].values()), format_func=lambda item: item[0])
        st.markdown(body)


def display(turn):
    question, language, kind, reply, ids = turn
    with st.chat_message("user"):
        st.text(question)
    with st.chat_message("assistant", avatar=":material/waves:"):
        if kind == "answered":
            st.text(reply)
        elif kind == "refused":
            st.warning(reply, icon=":material/lock:")
        else:
            st.info(reply, icon=":material/info:")
        for i in ids:
            name, body = DOCS[language][i]
            with st.expander(name, icon=":material/description:"):
                st.markdown(body)


for turn in state.history:
    display(turn)

st.caption(tr("Local model  ·  12 documents  ·  Ask one complete question at a time.",
              "Modèle local  ·  12 documents  ·  Posez une question complète à la fois."))
typed = st.chat_input(tr("Ask Lagune…", "Demandez à Lagune…"), max_chars=500)
if typed:
    state.pending = typed.strip()
    st.rerun()
if state.pending:
    with st.chat_message("user"):
        st.text(state.pending)
    try:
        with st.spinner(tr("Checking the documents…", "Consultation des documents…")):
            result = answer(state.pending, lang)
    except (OSError, ValueError, KeyError, TypeError):
        st.error(tr("I couldn’t verify a reply. Check Ollama and retry.", "Réponse non vérifiée. Vérifiez Ollama puis réessayez."))
        st.button(tr("Retry", "Réessayer"))
        st.button(tr("Dismiss", "Fermer"), on_click=choose, args=("",))
    else:
        state.history.append((state.pending, *result))
        state.pending = ""
        st.rerun()


