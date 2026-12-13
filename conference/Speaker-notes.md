# EvoMind | Three-minute speaker notes

Open EvoMind.html locally in Edge or Chrome. Press F for fullscreen, use Space, Right or Page Down to advance, Left or Page Up to return and Home to reset. Keep EvoMind.pdf open in a second window as a backup. The presentation is self-contained. No network, model or API key is needed. The calls are recorded and shortened for readability.

## 0:00–0:30 | Set the question

“Can a small AI learn when to ask for information and when to act? We gave a local language model two real functions in a simulated sorting room. It can look up a parcel’s assigned bin, or try to place it. Each attempt costs one of four turns. You’ll see two recorded trials.”

## 0:30–0:50 | Show progress

“Same sand parcel. Before training, our model tried Ruby, then Silver, then Bronze. After training it asked the sorter and went straight to Bronze. That’s one fewer call and two fewer mistakes. The middle box on the second line is the tool’s answer.”

## 0:50–1:10 | Let the room decide

“Here’s coffee. Its label is blank. Raise your hand if you’d spend one of your four turns looking up the bin.” Pause. Advance. “The sorter says Plum. Now what?” Advance. “It did exactly that. Two calls and we’re done.”

## 1:10–1:45 | The surprise

“Fresh trial. Same parcel and destination. This time the request says someone already tried Crimson and it failed.” Advance. “The model looks up coffee and gets Plum again. What do you think happens next?” Pause before revealing Crimson. “It picks the very bin that was ruled out. It asks twice more and gets the correct answer twice more. The coffee never moves.”

## 1:45–2:30 | Explain the measurement

“These are selected examples. Here is the full small test. On four blank labels the newer model searched and delivered every time. But it also searched on every visible label. Overall, deliveries fell from fifteen to thirteen out of sixteen. Teaching more retrieval came with a cost in this run.”

“We went back to the earlier checkpoint. We matched different situations for the same parcel and gave every training example equal weight. Can it act differently depending on what it already knows?”

## 2:30–3:00 | Close

“We tested stopping separately by showing four confirmed deliveries. The earlier model tried to place the parcel again every time. The new one said Done every time. But it searched even when the label was clear. It completed ten deliveries instead of fifteen. So we kept the earlier version as our reference.”

“Here’s the design question I want to leave you with. When you train an agent to ask for help, how do you teach it to recognize when it has enough information to act?”

## If asked

- The base is Qwen3.5-0.8B in direct mode. Training updated about 11 million parameters in its final feed-forward network. The rest stayed frozen.
- Each round uses two fresh parcel types and one seed. Both checkpoints within a round receive the same cases. Rounds use different cases, so compare the bars within each chart.
- Each efficient pair requires both assignments to be solved with the prescribed actions. A lucky guess can complete a delivery without passing the pair.
- The environment supplies some failed attempts and lookup results. We score using supplied information separately from initiating a lookup.
- This is a controlled learning experiment. It does not establish general independence or explain a model’s internal reasoning.
