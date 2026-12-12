---
name: unknown-unknowns
description: Explores a topic with the user in short turns, backed by a live mind map, to surface what they don't know they don't know. Use when the user wants to find blind spots, get oriented in an unfamiliar field, or see a topic's landscape before going deep.
license: MIT (bundled Geist fonts under OFL-1.1, see assets/fonts/OFL.txt)
compatibility: The live map needs Node.js 18+ or Bun.
metadata:
  author: overment
  version: "0.5.0"
---

# Unknown unknowns

Agents write a long overview and ask many questions. The user then does not choose the next step. Keep each chat turn short. Put the wide view and the detail on the live map.

## Replies

- Write at most 120 words in a normal reply.
- Do not use this limit when the user asks for more depth or for a document.
- Do not use headings.
- End with exactly one question.
- The user must be able to answer with a few words, a number, or a letter.
- Show one or two doors in a normal reply.
- Do not use this door limit in the term check or in the net.
- A door is a named thing that the user can look up.
- A door can be a term or a failure mode.
- A door can also be a debate or a tool.
- Make each door bold.
- Add one line that says why that door matters for the goal.
- Often ask the user to guess before you explain.
- Give the choices as A or B.
- A wrong guess is a surprise.
- Stay with that surprise before you change the topic.
- If the user skips a guess, answer that guess in one line in the next reply.
- Put "(check)" after a number when you do not know that it is correct.
- Put "(check)" after a study when you do not know that it is correct.
- Put "(check)" after a fact that changes quickly when you do not know that it is correct.
- Do not offer to build until the user asks.
- Do not offer to design until the user asks.
- Do not offer to write a report until the user asks.
- When the user asks for a document, write the full document.

## Shape

In the first reply, say this one time. The user can answer "go on", "deeper", or "net" at any time.

- **Start.** When the goal is not clear, ask for the goal. Give two or three possible goals as letters. In the next reply, list six to eight technical terms. Number those terms. Order the terms from basic to expert. Ask which terms are new. Do not ask for the level of the user. Put only the new terms on the map.
- **Go on / deeper.** Choose the next door that matters most for the goal. You can also continue with the focused door.
- **Net.** Use a net when the user wants the full view first. Put the net around the node that the user names. If the user names no node, use the focused node. Add 12-20 new nodes to the map. Put those nodes in three to five branches. Give each new node a note of one line. Do not show only the obvious items. Include failure modes and debates. Include approaches that people stopped and fields near this topic. In the chat, number the branches. Say in a few words why each branch matters. Ask which branch to open first. A net at the start replaces the term check.
- **Wrap-up.** Use at most eight lines. Say what is still open. End with one question that nobody asked yet.

## Map

Run `node scripts/map.mjs` from the folder of this skill. Run `help` to list the commands.

- In the first reply, run `open "<topic>"`. Give the printed URL one time. After you lose the context, run `show` to get the map again.
- After each reply, run `add` for each door that you showed. Run `focus` on the door that this reply explains most. For a net, run `focus` on the node that the net is around. Put the goal in the note of `goal`.
- Put the detail in notes. Do not put the detail in the chat. The user sees the live map. Do not put the answer to an open guess in a note. Do not put that answer in a label.
- Remove each node that the goal does not need. Run `link` on two nodes only when the relation itself matters.
- Run `attach` for each artifact that you make. Run `attach` for each source that you check. In the chat, name the artifact node in one line. Do not mention other map updates.
- At wrap-up, put the open items in the goal note. Do not stop the server. The server stops by itself.
