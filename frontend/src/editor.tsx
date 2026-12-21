import { Compartment, EditorState } from "@codemirror/state";
import { oneDark } from "@codemirror/theme-one-dark";
import { keymap, placeholder } from "@codemirror/view";
import { basicSetup, EditorView } from "codemirror";
import { useEffect, useRef } from "react";
const language = {
  python: () => import("@codemirror/lang-python").then((m) => m.python()),
  javascript: () =>
    import("@codemirror/lang-javascript").then((m) => m.javascript()),
  c: () => import("@codemirror/lang-cpp").then((m) => m.cpp()),
  cpp: () => import("@codemirror/lang-cpp").then((m) => m.cpp()),
  java: () => import("@codemirror/lang-java").then((m) => m.java()),
  sql: () =>
    import("@codemirror/lang-sql").then((m) => m.sql({ dialect: m.SQLite })),
};
export function Editor({
  value,
  lang,
  light,
  change,
  run,
}: {
  value: string;
  lang: string;
  light: boolean;
  change: (s: string) => void;
  run: () => void;
}) {
  const el = useRef<HTMLDivElement>(null),
    editor = useRef<EditorView | null>(null),
    theme = useRef(new Compartment()),
    callbacks = useRef({ change, run });
  callbacks.current = { change, run };
  useEffect(() => {
    if (!el.current) return;
    const syntax = new Compartment();
    const view = new EditorView({
      parent: el.current,
      state: EditorState.create({
        doc: value,
        extensions: [
          basicSetup,
          syntax.of([]),
          theme.current.of(light ? [] : oneDark),
          EditorView.lineWrapping,
          EditorView.contentAttributes.of({
            "aria-label": "Mission source code",
            spellcheck: "false",
          }),
          placeholder("Write your program here…"),
          keymap.of([
            {
              key: "Mod-Enter",
              run: () => {
                callbacks.current.run();
                return true;
              },
            },
          ]),
          EditorView.updateListener.of((u) => {
            if (u.docChanged) callbacks.current.change(u.state.doc.toString());
          }),
        ],
      }),
    });
    editor.current = view;
    void (language[lang as keyof typeof language] || language.python)()
      .then((extension) => {
        if (editor.current === view)
          view.dispatch({ effects: syntax.reconfigure(extension) });
      })
      .catch(() => {
        if (editor.current === view)
          view.dom.setAttribute(
            "aria-description",
            "Language tools could not load. Plain-text editing is available.",
          );
      });
    return () => {
      editor.current = null;
      view.destroy();
    };
  }, [lang]);
  useEffect(() => {
    const v = editor.current;
    if (v && v.state.doc.toString() !== value)
      v.dispatch({
        changes: { from: 0, to: v.state.doc.length, insert: value },
      });
  }, [value]);
  useEffect(() => {
    editor.current?.dispatch({
      effects: theme.current.reconfigure(light ? [] : oneDark),
    });
  }, [light]);
  return <div ref={el} className="code-editor" />;
}
