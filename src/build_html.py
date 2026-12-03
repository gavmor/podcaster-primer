from pathlib import Path
from html import escape
"""Canonical source of the workbook: generates build/workbook.html, which Takumi renders to PDF."""
P=Path(__file__).resolve().parent.parent/'build'
P.mkdir(exist_ok=True)
colors=['#087d79','#aa5c38','#80519a','#3b7198','#a2556c','#76802e']
pages=[]
def box(title,body,color='#087d79'):
 return f'<div class="box" style="border-color:{color}"><h3>{title}</h3><p>{body}</p></div>'
def lines(n=3): return '<div class="lines">'+'<div></div>'*n+'</div>'
PRACTICE_NOTE='Checklists are for practice and reflection, not a script to follow during every episode. Discovering a thought while you are talking counts.'
def note(text=PRACTICE_NOTE):
 """Small reminder strip, kept out of the bordered boxes. Defaults to the practice-not-a-script note."""
 return f'<div class="note">{text}</div>'
def _ck(body,n=''):
 """One checkbox row: a print-drawn empty square (no font glyph, no form input) beside its text."""
 return f'<div class="ck"><span class="cb"></span><div>{n}{body}</div></div>'
def _yn(q): return f'<div class="yn"><div class="q">{q}</div>{_ck("Yes")}{_ck("No")}</div>'
def lesson(title,goal,example,steps,listen,retry,color='#087d79'):
 """One print-ready lesson block: Goal / Example / Try it / Listen back / Retry.

 title   heading of the block, e.g. 'PRACTICE / Finish a thought'
 goal    one plain sentence saying what the reader will be able to do
 example list of (label, text) pairs for the worked example, e.g. [('Thought','…'),('Landing','…')]
 steps   list of strings; each becomes a numbered checkbox step she can finish
 listen  list of strings; each becomes a question with Yes and No checkboxes
 retry   one sentence: a different prompt, or an invitation to send the recording for feedback
 color   border colour, same palette as box()

 Text arguments are raw HTML, like box(), so <b>/<i>/<a> are allowed; an empty
 list or string omits that section. The block avoids splitting across pages and
 draws its own checkboxes so they print.
 """
 out=[f'<div class="lesson" style="border-color:{color}"><h3>{title}</h3>']
 for label,html in (
  ('GOAL',f'<p>{goal}</p>' if goal else ''),
  ('EXAMPLE','<div class="eg">'+''.join(f'<div><b>{lab}:</b> {txt}</div>' for lab,txt in example)+'</div>' if example else ''),
  ('TRY IT',''.join(_ck(s,f'<b>{i}.</b> ') for i,s in enumerate(steps,1))),
  ('LISTEN BACK',''.join(_yn(q) for q in listen)),
  ('RETRY',f'<p>{retry}</p>' if retry else '')):
  if html: out.append(f'<div class="lh">{label}</div>'+html)
 return ''.join(out)+'</div>'
def words(items):
 """Glossary list: each item is (term, one plain sentence, example). Terms are defined in the order given."""
 return ''.join(f'<div class="wd"><b>{t}</b> {d} <i>Example:</i> {e}</div>' for t,d,e in items)
def page(k,title,subtitle,body,c='#087d79'):
 pages.append(f'<section><div class="bar" style="background:{c}"></div><div class="eyebrow">{k}</div><h1>{title}</h1><div class="sub">{subtitle}</div>{body}<div class="folio">PANDA / SPEAKING PRACTICE FOR YOUR PODCAST &nbsp; • &nbsp; {len(pages)+1:02}</div></section>')

# 1. Cover. Uses no workbook term: every term is defined on the next two pages.
page('A PRIVATE GUIDED COURSE','Speaking practice for your podcast','Five topics • short exercises • listen to yourself, then try again',
 box('What you will do','You will talk about an idea for a few minutes. You will record yourself. You will play the recording and check it with yes or no questions. Then you will try again. This is practice. It is not a test.')
 +box('Your goal','To make a solo podcast where you speak in a natural way. Later, you will do it without a full script.',colors[3])
 +'<div class="row">'+box('Your choices','You can pause, choose another question, use an imagined example, take notes, or stop and return another day. A second try never has a penalty.',colors[1])
 +box('Your recordings','You decide to keep, delete, or share a recording. A person you trust may help you listen. Nobody needs your recordings.',colors[2])+'</div>'
 +'<h3>Before you start, write three topics you could talk about for two minutes:</h3>'+lines(3))

# 2. Words, in the order each is needed. Each definition uses only words defined above it.
page('START HERE','Words used in this workbook','Read this page first. Each word has one short meaning and one example.',
 '<div class="wlist">'+words([
 ('Recording','is the sound file you make with your phone.','a two-minute voice note.'),
 ('Listener','is a person who hears your recording; it can be you, later.','You play your recording tomorrow.'),
 ('Thought','is one idea that you say from start to end.','“I like rainy days because the street is quiet.”'),
 ('Detail','is one small, exact thing, such as a sound, a place, or an action.','“The singer’s voice gets very quiet.”'),
 ('Move','is one small thing you do with your voice to help the listener follow your thought.','Asking a question is a move.'),
 ('Thread','is one detail or question that you choose to follow.','“I will follow the quiet voice.”'),
 ('Landing','is the sentence where you finish a thought.','“I think the quiet part makes me pay closer attention.”'),
 ('Turn','is the place where your idea changes direction.','“But maybe I like this song because of a memory.”'),
 ('Opening','is your first sentence or two.','“Why does the quiet part make my skin feel cold?”'),
 ('Prompt','is a question or task that tells you what to talk about.','“Talk about a song you like.”'),
 ('Retry','means to record again with one change.','Record the same song again and add one detail.'),
 ])+'</div>')

# 3. The six moves. Every move is defined here before any lesson uses it.
page('START HERE','Six moves for your voice','A move is one small thing you do with your voice. You will practice these six moves in the lessons.',
 box('MOMENT','MOMENT means you describe one small scene that a listener can picture. <i>Example:</i> “The music stopped, and the room went still.”')
 +box('FIND A THREAD','FIND A THREAD means you choose one detail or question to follow. <i>Example:</i> “The part I want to follow is the sudden silence.”',colors[1])
 +box('STAY WITH IT','STAY WITH IT means you say two or more sentences about the same detail before you move on. <i>Example:</i> “That silence reminds me of waiting. I wonder why waiting feels so strong.”',colors[2])
 +box('NAME THE TURN','NAME THE TURN means you say a signal word, such as “but” or “then again”, when your idea changes direction. <i>Example:</i> “Then again, maybe I was reacting to the memory, not the song.”',colors[3])
 +box('FIND A LANDING','FIND A LANDING means you finish a thought with a sentence such as “I think…” or “For now, I think…”. <i>Example:</i> “For now, I think the waiting matters to me.”',colors[4])
 +box('OPEN DOOR','OPEN DOOR means you end with a real question that you cannot answer yet. <i>Example:</i> “What is it about that moment that makes me stop and listen?”',colors[5]),colors[2])

# 4. The method. Must keep the SPEAK_FIRST sentence (tools/check_pdf.py).
page('THE METHOD','How each exercise works','Every exercise has five parts, always in this order.',
 box('The five parts','<b>Goal</b> says what you will do.<br><b>Example</b> is a made-up example. Its parts have names. It is not a fact.<br><b>Try it</b> has steps. Record yourself. Tick each box when you finish a step.<br><b>Listen back</b> has questions. Play your recording and tick Yes or No.<br><b>Retry</b> gives you a different prompt. Or you can send the recording to a person you trust and ask for specific comments.')
 +box('Rules for Listen back','Play the recording before you answer. If you do not play it, leave the boxes empty. Listen for words and ideas only. Do not judge your accent, speed, pitch, or fluency. A No answer is not a failure. It shows what to try next.',colors[1])
 +box('Speak first, then research','Speak first; research afterward if you wish. Say your own ideas before you look anything up. Look up facts only after you record. The checklist “Before you publish” is near the end of this workbook.',colors[3])
 +note()
 +box('You can always','Use notes. Pause. Start again. Choose an imagined example. Use fewer notes next time, or none, when you want to.',colors[2]),colors[1])

# 5-14. Five topics x two exercises. Each exercise is a full Goal / Example / Try it / Listen back / Retry block.
SOUNDS='Did the words sound like me?'
modules=[
('Why do songs give us chills?','OPEN DOOR and FIND A THREAD',[
 dict(sub='Exercise A: open with a question (OPEN DOOR)',title='EXERCISE A / Open with a question',
  goal='Start your recording with a real question, so the listener knows what you will talk about.',
  example=[('Opening question','“Why does the quiet part before the last chorus give me goosebumps?”'),('Detail','“The singer’s voice gets very soft, and the drums stop.”')],
  steps=['Choose one song, or imagine one.','Start recording.','In your first sentence, ask one question about the song. Start with “Why”, “How”, or “What”.','Say one detail that you hear in the song.','Stop recording.'],
  listen=['Can I point to the question in my first sentence?','Can I point to one detail from the song?',SOUNDS],
  retry='Record again with a different song. Or send the recording and ask: “Where is my question?”'),
 dict(sub='Exercise B: follow one detail (FIND A THREAD)',title='EXERCISE B / Follow one detail',
  goal='Choose one detail and say more about it before you change topic.',
  example=[('Detail','“The pause before the chorus.”'),('It reminds me of','“It reminds me of waiting at a door for a friend.”'),('I wonder','“I wonder why waiting feels so strong in my body.”')],
  steps=['Choose a song moment, real or imagined.','Start recording.','Say one detail from that moment.','Say “It reminds me of…” and finish the sentence.','Say “I wonder…” and finish the sentence.','Stop recording.'],
  listen=['Can I point to the detail I chose?','Can I point to the sentence that starts “It reminds me of”?','Did I say at least two sentences about the same detail?',SOUNDS],
  retry='Choose a different detail from the same song and record again. Or send the recording and ask: “Which detail was clear?”')]),
('Does creativity need rules?','MOMENT and NAME THE TURN',[
 dict(sub='Exercise A: tell one small scene (MOMENT)',title='EXERCISE A / Tell one small scene',
  goal='Describe one scene so that a listener can picture it.',
  example=[('Where','“I am at my kitchen table with paper and a blue pencil.”'),('Action','“I press the blue pencil hard on the paper.”'),('What happened','“At first the picture looks empty.”')],
  steps=['Choose an activity, such as drawing, cooking, or writing.','Choose one rule for it, such as “only one color” or “only five minutes”. The rule can be imagined.','Start recording.','Say where you are.','Say one thing you do with your hands.','Say what happened.','Stop recording.'],
  listen=['Can I point to the words that say where I am?','Can I point to a sentence that says what I do?',SOUNDS],
  retry='Record the same scene again and add one thing you can see, hear, or touch.'),
 dict(sub='Exercise B: say where your idea changes (NAME THE TURN)',title='EXERCISE B / Say where your idea changes',
  goal='Tell the listener when your idea changes direction.',
  example=[('First idea','“The one-color rule made drawing hard.”'),('Turn','“But then I noticed more shapes.”'),('New idea','“Maybe a rule gives me a clear place to start.”')],
  steps=['Start recording.','Say one thing that a rule made hard.','Say a signal word: “but”, “then again”, or “on the other hand”.','Say one thing the same rule made easier.','Stop recording.'],
  listen=['Can I point to the signal word?','Does the sentence after the signal word say something different from the sentence before it?',SOUNDS],
  retry='Record again with a different activity and a different rule.')]),
('Why remember some moments and forget others?','FIND A THREAD and STAY WITH IT',[
 dict(sub='Exercise A: pick one detail from a memory (FIND A THREAD)',title='EXERCISE A / Pick one detail from a memory',
  goal='Choose one detail from a memory and say clearly what it is.',
  example=[('Memory','“A rainy afternoon at home.”'),('Remember','“I remember the rain on the window.”'),('Forgot','“I do not remember what we talked about.”')],
  steps=['Choose a safe memory, real or imagined.','Write one detail from it on a note, in three words or fewer.','Start recording.','Say “I remember…” and name the detail.','Say “I do not remember…” and name one thing you forgot.','Stop recording.'],
  listen=['Can I point to the sentence that starts “I remember”?','Can I point to the sentence that starts “I do not remember”?',SOUNDS],
  retry='Record again with a different memory.'),
 dict(sub='Exercise B: say more about one detail (STAY WITH IT)',title='EXERCISE B / Say more about one detail',
  goal='Say two or more sentences about one detail before you move on.',
  example=[('Detail','“The rain on the window.”'),('Sentence 1','“It reminds me of waiting for someone.”'),('Sentence 2 (a guess)','“Maybe I remember it because I was waiting for good news.”'),('Sentence 3','“I wonder why the rain stayed in my mind, and not the words.”')],
  steps=['Start recording.','Say one detail from a memory.','Say “It reminds me of…” and finish the sentence.','Say “Maybe…” and guess why you remember this detail.','Say “I wonder…” and finish the sentence.','Stop recording.'],
  listen=['Did I say at least two sentences about the same detail?','Can I point to the sentence where I make a guess with “maybe”?',SOUNDS],
  retry='Record again with a different memory and a different detail. Or send the recording and ask: “Which sentence is a guess?”')]),
('Can a place change who we are?','NAME THE TURN and STAY WITH IT',[
 dict(sub='Exercise A: say more about a place (STAY WITH IT)',title='EXERCISE A / Say more about a place',
  goal='Describe a place with one detail and say what you feel there.',
  example=[('Place','“The library near my home.”'),('Detail','“The room is quiet and smells like paper.”'),('Feeling','“When I am there, I feel calm.”'),('Idea','“I think I feel braver in that place.”')],
  steps=['Choose a place, real or imagined.','Start recording.','Say the name of the place.','Say one detail that you see, hear, or smell there.','Say “When I am there, I feel…” and finish the sentence.','Say “I think…” about how the place may change you.','Stop recording.'],
  listen=['Can I point to the detail of the place?','Can I point to the sentence about my feeling?',SOUNDS],
  retry='Record again with a different place.'),
 dict(sub='Exercise B: name the turn to another reason (NAME THE TURN)',title='EXERCISE B / Name the turn to another reason',
  goal='Tell the listener that something else may also matter, and say where your idea changes.',
  example=[('First idea','“I felt braver in that library.”'),('Turn','“But I was also meeting new people.”'),('New idea','“So maybe the place is only one reason.”')],
  steps=['Start recording.','Say one way that a place may have changed you.','Say “But…” or “Then again…”.','Say one other reason that may matter.','Say “So maybe…” and finish the sentence.','Stop recording.'],
  listen=['Can I point to the signal word?','Does the sentence after the signal word give a different reason?','Did I say “maybe” or “I think” where I am not sure?',SOUNDS],
  retry='Record again with a different place and a different second reason.')]),
('Is confidence something we have or practice?','FIND A LANDING and OPEN DOOR',[
 dict(sub='Exercise A: finish a thought (FIND A LANDING)',title='PRACTICE / Finish a thought',
  goal='Make it clear to a listener where one thought ends before you move to another.',
  example=[('Thought','“This song gives me chills when the singer’s voice gets quieter.”'),('Landing','“I think the quiet part makes me pay closer attention.”'),('Next thought','“That makes me wonder whether waiting for something matters too.”')],
  steps=['Choose a moment when you tried something again, or a song moment that you like. Say which one.','Describe that one moment in one or two sentences.','Say what you notice or feel.','Add one sentence that finishes the thought. Start with “I think…” or “I’m wondering…”.','Pause for two seconds. Then start a new thought, or stop.'],
  listen=['Can I point to the sentence where I finished the thought?','If my idea changed direction, did I say a signal word first?',SOUNDS],
  retry='Record again with a different moment. Or send the recording and ask: “Where did my thought end?”'),
 dict(sub='Exercise B: end with an open question (OPEN DOOR)',title='EXERCISE B / End with an open question',
  goal='End with a real question, so the listener can think about it too.',
  example=[('Thought','“I felt more able after I tried again.”'),('Landing','“For now, I think practice helps.”'),('Open question','“I still wonder what else matters.”')],
  steps=['Start recording.','Say what happened when you tried something again.','Say a landing that starts with “For now, I think…”.','Say a question that you cannot answer yet. Start with “I wonder…” or “What else…”.','Pause for two seconds.','Stop recording.'],
  listen=['Can I point to my landing sentence?','Can I point to my question?','Is my question something I really do not know yet?',SOUNDS],
  retry='Record again with a new topic. Try it with no notes if you want. Notes are always fine. Or send the recording and ask: “Is my question clear?”')])]
for i,(topic,moves,exs) in enumerate(modules):
 c=colors[i]
 for j,e in enumerate(exs):
  ec=colors[(i+j)%6]
  page(f'MODULE {i+1:02} / LESSON / EXERCISE A' if j==0 else f'MODULE {i+1:02} / EXERCISE B',topic,f'Moves in this lesson: {moves}. {e["sub"]}',
   lesson(e['title'],e['goal'],e['example'],e['steps'],e['listen'],e['retry'],ec)+'<h3>Notes or a phrase I want to keep:</h3>'+lines(2),ec)

# 15. Final recording.
page('FINAL RECORDING','A new question, in your own words','You have practiced each move. Now use them on a question that is new to you.',
 lesson('FINAL / Speak on a new question','Speak about a new question and use your own words.',
  [('Opening question','“Does music help me study?”'),('Detail','“Last night, quiet piano made my room feel calm.”'),('Turn','“But the same music made me sleepy.”'),('Landing','“For now, I think quiet music helps me start, but not keep going.”')],
  ['Choose this question: “Can a small habit change a day?” Or write your own question.','Put the workbook away. Notes are fine if you want them.','Start recording.','Open with your question, then say one detail.','Say a turn, then a landing. Stop recording.'],
  ['Can I point to my question?','Can I point to a detail?','Can I point to the signal word of a turn?','Can I point to the sentence where I finished a thought?',SOUNDS],
  'Choose one question above that you answered No. Record only that part again. Or send the recording and ask for specific comments.',colors[1])
 +'<h3>Question I chose / recording label:</h3>'+lines(2),colors[1])

# 16. Optional table: yes/no evidence only; no scores; no rating of voice.
page('OPTIONAL ASSESSMENT TABLE','Look for words you can point to','Use only the final recording. Write the exact words or the time. A blank is fine.',
 '<table><tr><th>What to look for</th><th>Yes: the words or time</th><th>No</th></tr><tr><td>A question or a detail at the start</td><td></td><td></td></tr><tr><td>Two sentences about one detail</td><td></td><td></td></tr><tr><td>A signal word where the idea turns</td><td></td><td></td></tr><tr><td>A landing sentence that finishes a thought</td><td></td><td></td></tr></table>'
 +box('What this table is','It lists words that you can find on your recording. It does not rate your accent, speed, pitch, or fluency. A No is not a failure. It shows one thing to try next.',colors[3])
 +'<h3>One thing I will try next:</h3>'+lines(3),colors[3])

# 17. Moved from the old method page: the research-after-speaking rules, as yes/no checks.
page('BEFORE YOU PUBLISH','Before you publish','You never have to publish. If you want to, answer these questions about one recording.',
 '<div class="lesson" style="border-color:'+colors[4]+'"><h3>Publish checklist</h3>'
 +''.join(_yn(q) for q in ['Did I say my own ideas first, before I looked anything up?','Is every fact from outside my own life checked in a reliable source? A reliable source is a book or website by experts, or the original document.','Did I fix or remove every fact that I could not check?','Did I say “I think” or “maybe” where I was not sure?','Do I want to publish this recording?'])
 +'</div>'+note(),colors[4])

# 18. Sources.
page('SOURCES & RECOMMENDED LINKS','Follow the ideas further','These sources shaped the design. They do not prove that this exact course works.',
 box('Pattern language','Alexander, Ishikawa, Silverstein et al., <i>A Pattern Language</i> (1977), is about building and town design. It describes patterns, which are small answers to common problems. The six moves in this workbook use that idea. The moves are our own, not Alexander’s patterns. Helpful analysis: <a href="https://doi.org/10.1186/s40410-017-0073-1">doi.org/10.1186/s40410-017-0073-1</a>.')
 +box('Learning & feedback','Agarwal, Nunes & Blunt (2021) reviewed studies of retrieval practice in classrooms: <a href="https://doi.org/10.1007/s10648-021-09595-9">doi.org/10.1007/s10648-021-09595-9</a>. Retrieval practice means trying to remember something instead of reading it again. Practice and feedback shaped the Try it, Listen back, and Retry steps. Recall studies do not show that this speaking course works.',colors[2])
 +box('Practical podcast outlines','Substack: <a href="https://substack.com/how-to-start-a-podcast/podcast-script">podcast script templates</a>. PodRewind: <a href="https://podrewind.com/blog/solo-podcast-script-templates">solo podcast templates</a>. Both give advice from practice. They do not show that a script or outline is always better.',colors[1])
 +box('Earlier workbook source','Ernest Adams, <i>Fundamentals of Game Design</i>, 3rd ed., chapter 16: tutorial-level design. The earlier workbook also cited Regina Larko’s <a href="https://www.hashtagimpact.com/wp-content/uploads/2019/10/Template-Solo-Podcast-Outline-and-Script-.pdf">solo outline template</a>. These are design examples, not podcast-learning trials.',colors[3]),colors[1])
css='''@page{size:letter;margin:.48in .55in}*{box-sizing:border-box}body{font-family:Geist,sans-serif;color:#19283a;font-size:16px;line-height:1.36;margin:0}section{break-after:page}section:last-child{break-after:auto}.bar{height:5px;margin-bottom:10px}.eyebrow{font-size:12px;font-weight:700;letter-spacing:.5px}h1{font-size:28px;line-height:1.12;margin:5px 0 5px}h3{font-size:15px;line-height:1.2;margin:0 0 5px}.sub{color:#44566a;margin-bottom:12px}.box{border:2px solid;border-radius:15px;padding:10px 12px;margin:8px 0;background:white}p{margin:0}.row{display:flex;gap:10px}.row>.box{flex:1}.lines div{height:29px;border-bottom:1px solid #91a0aa}.folio{font-size:11px;color:#536477;margin-top:12px}table{width:100%;border-collapse:collapse;margin:15px 0;font-size:14px}td,th{border:1px solid #879aa4;padding:7px;vertical-align:top;text-align:left}th{background:#eef7f5}a{color:#155d83}.lesson{border:2px solid;border-radius:15px;padding:10px 12px;margin:8px 0;background:white;break-inside:avoid;page-break-inside:avoid}.lh{font-size:12px;font-weight:700;letter-spacing:.5px;color:#44566a;margin:9px 0 3px}.eg{border-left:3px solid #c3d0d8;padding-left:9px}.ck{display:flex;gap:7px;margin:3px 0}.cb{flex:none;width:12px;height:12px;border:1.5px solid #19283a;border-radius:3px;background:white;margin-top:3px}.yn{display:flex;gap:10px;margin:3px 0}.yn>.q{flex:1}.yn>.ck{flex:none;margin:0}.note{border:2px dashed #879aa4;border-radius:15px;padding:8px 12px;margin:8px 0;background:#f1f6f5;font-size:14px;break-inside:avoid;page-break-inside:avoid}.wd{border-bottom:1px solid #c3d0d8;padding:5px 0}'''
html='<!doctype html><html><head><meta charset="utf-8"><title>Panda’s Guided Podcast Course</title><style>'+css+'</style></head><body>'+''.join(pages)+'</body></html>'
(P/'workbook.html').write_text(html,encoding='utf-8')
print('Wrote',len(pages),'source pages')

# ===========================================================================
# POCKET CARD
# ---------------------------------------------------------------------------
# A second, independent output: build/pocketmod.html, a condensed eight-page
# card derived from the workbook above. Nothing above this line reads anything
# below it, so the 18-page workbook is unaffected.
#
# Each logical page is one <div class="page"> of exactly 2.75in x 4.25in, and
# they are emitted in reading order 1-8. Imposing those eight pages onto one
# folded letter sheet happens later, outside this file.
#
# Why one eight-page card and not several: the eight pages hold the five
# practice cards plus the three pages they need to be usable on their own
# (how to use it, the words, the two checklists). A second card would split
# the five topics across two sheets, so the reader would have to carry both
# to practise, and each sheet would repeat the words page. See the task
# record for the full list of what the workbook has and this card does not.
# ===========================================================================
pm_pages=[]
PM_SOUNDS='Did the words sound like me?'
def pm_page(kicker,title,body,c='#087d79'):
 """One pocket-card page, appended in reading order. Folio names its own number."""
 n=len(pm_pages)+1
 pm_pages.append(f'<div class="page"><div class="bar" style="background:{c}"></div><div class="eyebrow">{kicker}</div><h1>{title}</h1>{body}'
  f'<div class="folio">PANDA · SPEAKING PRACTICE · PAGE {n} OF 8</div></div>')
def pm_steps(items):
 """Numbered plain steps with a hanging indent; no checkbox (these are instructions, not practice)."""
 return ''.join(f'<div class="st"><b>{i}.</b> {s}</div>' for i,s in enumerate(items,1))
def pm_words(items):
 """Glossary rows: (word, one plain meaning). Each meaning uses only words defined above it."""
 return ''.join(f'<div class="wd"><b>{t}</b> {d}</div>' for t,d in items)
def pm_card(topic,title,moves,goal,example,steps,listen,retry,c):
 """One practice card: the same five parts, in the same order, as lesson() in the workbook.

 moves names the workbook moves this card practises; it rides on the GOAL label so the
 card title can stay short, plain English.
 """
 body=''.join(f'<div class="lh">{label}</div>'+html for label,html in (
  (f'GOAL · {moves}',f'<p>{goal}</p>'),
  ('EXAMPLE','<div class="eg">'+''.join(f'<div><b>{lab}:</b> {txt}</div>' for lab,txt in example)+'</div>'),
  ('TRY IT · RECORD YOURSELF',''.join(_ck(s,f'<b>{i}.</b> ') for i,s in enumerate(steps,1))),
  ('LISTEN BACK · PLAY IT FIRST',''.join(_yn(q) for q in listen)),
  ('RETRY',f'<p>{retry}</p>')))
 pm_page(topic,title,body,c)

# Page 1. Cover and how to use. Uses no workbook term: the words come on page 2.
pm_page('A POCKET CARD','Speaking practice for your podcast',
 '<p>You talk about one idea for a few minutes. You record yourself. You play the recording and answer yes or no. Then you try again. This is practice. It is not a test.</p>'
 +'<div class="lh">HOW TO USE THIS CARD</div>'
 +pm_steps(['Read page 2 first. It explains the words.',
  'Choose any card from pages 3 to 7.',
  'Read Goal and Example.',
  'Do the steps in Try it. Record yourself on your phone.',
  'Play it back. Answer the Listen back questions.',
  'Do the Retry. Use the same card again any day.'])
 +'<div class="note">These lists are for practice, not a script to read while you record. You can pause, use notes, or stop and come back another day.</div>'
 +'<div class="lh">WHAT IS ON EACH CARD</div>'
 +''.join(f'<div class="toc">{t}</div>' for t in [
  'Page 3 · Why do songs give us chills?',
  'Page 4 · Does creativity need rules?',
  'Page 5 · Why remember some moments?',
  'Page 6 · Can a place change who we are?',
  'Page 7 · Is confidence a thing we practise?',
  'Page 8 · Two checklists']))

# Page 2. Words, in the order each is needed. Every meaning uses only words defined above it.
pm_page('START HERE','Words used on this card',
 '<p>Read this page before the practice cards.</p><div class="wlist">'+pm_words([
 ('Recording','is the sound file you make with your phone.'),
 ('Listener','is a person who hears your recording. It can be you, later.'),
 ('Detail','is one small, exact thing: a sound, a place, or an action. Example: “The singer’s voice gets very soft.”'),
 ('Thought','is one idea that you say from start to end.'),
 ('Landing','is the sentence where you finish a thought. It often starts with “I think…”.'),
 ('Signal word','is a word such as “but”, “then again”, or “so maybe”. You say it when your idea changes direction.'),
 ('Turn','is the place where your idea changes direction. You mark it with a signal word.'),
 ('Open question','is a real question that you cannot answer yet. Example: “What else matters?”'),
 ('Retry','means to record again with one change.'),
 ])+'</div>'
 +'<div class="note">The words in capital letters, such as OPEN DOOR, are the names of the moves in the full workbook. You do not need them to use this card.</div>',colors[2])

# Pages 3-7. One practice card per topic: the workbook's five topics and move names, condensed.
pm_card('TOPIC 1 · Why do songs give us chills?','Open with a question','OPEN DOOR · FIND A THREAD',
 'Start with a real question. Then add one detail.',
 [('Question','“Why does the quiet part give chills?”'),
  ('Detail','“The singer’s voice gets very soft.”'),
  ('More','“It reminds me of waiting for a friend.”')],
 ['Choose one song, real or imagined.',
  'Start recording.',
  'Ask one question about the song.',
  'Start it with “Why”, “How”, or “What”.',
  'Say one detail that you hear.',
  'Say “It reminds me of…” and finish it.',
  'Stop recording.'],
 ['Can I point to my question?',
  'Did I stay with one detail?',PM_SOUNDS],
 'Record again with a different song. Or send it to a person you trust and ask: “Where is my question?”',colors[0])

pm_card('TOPIC 2 · Does creativity need rules?','Tell one scene, then turn','MOMENT · NAME THE TURN',
 'Tell one small scene. Then show where it turns.',
 [('Scene','“I am at my table with a blue pencil.”'),
  ('First idea','“The one rule made drawing hard.”'),
  ('Turn','“But then I noticed more shapes.”')],
 ['Choose an activity: drawing or cooking.',
  'Choose one rule, such as “only one colour”.',
  'Start recording.',
  'Say where you are and what your hands do.',
  'Say one thing the rule made hard.',
  'Say a signal word, then what it made easier.',
  'Stop recording.'],
 ['Did I say where I am?',
  'Can I point to my signal word?',PM_SOUNDS],
 'Record again with a different activity and a different rule.',colors[1])

pm_card('TOPIC 3 · Why remember some moments?','Stay with one detail','FIND A THREAD · STAY WITH IT',
 'Pick one detail. Say two or more sentences on it.',
 [('Detail','“The rain on the window.”'),
  ('Then','“It reminds me of waiting for someone.”'),
  ('Then','“Maybe I was waiting for good news.”')],
 ['Choose a safe memory, real or imagined.',
  'Start recording.',
  'Say “I remember…” and name one detail.',
  'Say “It reminds me of…” and finish it.',
  'Say “Maybe…” and guess why you remember it.',
  'Stop recording.'],
 ['Did I stay with one detail?',
  'Can I point to my “maybe” guess?',PM_SOUNDS],
 'Record again with a different memory and a different detail.',colors[2])

pm_card('TOPIC 4 · Can a place change who we are?','A place, and a second reason','NAME THE TURN · STAY WITH IT',
 'Say how a place changes you. Then add a reason.',
 [('Place','“The library. It smells like paper.”'),
  ('Feeling','“There I feel calm, and a bit braver.”'),
  ('Turn','“But I was also meeting new people.”')],
 ['Choose a place, real or imagined.',
  'Start recording.',
  'Name the place and one thing you notice.',
  'Say “When I am there, I feel…”.',
  'Say a signal word, then one other reason.',
  'Say “So maybe…” and finish it.',
  'Stop recording.'],
 ['Can I point to one detail?',
  'Did a new reason follow my signal word?',PM_SOUNDS],
 'Record again with a different place and reason.',colors[3])

pm_card('TOPIC 5 · Is confidence a thing we practise?','Land a thought, then open a door','FIND A LANDING · OPEN DOOR',
 'Finish one thought. Then ask an open question.',
 [('Thought','“I felt more able after I tried again.”'),
  ('Landing','“For now, I think practice helps.”'),
  ('Question','“I still wonder what else matters.”')],
 ['Think of a time you tried something again.',
  'Start recording.',
  'Say what happened, in one or two sentences.',
  'Say a landing: “For now, I think…”.',
  'Say a question you cannot answer yet.',
  'Start it with “I wonder…”.',
  'Pause two seconds, then stop recording.'],
 ['Can I point to my landing?',
  'Is my question really open?',PM_SOUNDS],
 'Record again with a new topic. Try it with no notes if you want. Notes are always fine.',colors[4])

# Page 8. The two checklists that the practice cards assume. No new teaching.
pm_page('BACK PAGE','Two checklists',
 '<div class="lh">RULES FOR LISTEN BACK</div>'
 +pm_steps(['Play the recording before you answer. If you do not play it, leave the boxes empty.',
  'Listen for words and ideas only. Do not judge your accent, speed, or pitch.',
  'A No answer is not a failure. It shows one thing to try next.'])
 +'<div class="lh">BEFORE YOU PUBLISH · YOU NEVER HAVE TO</div>'
 +''.join(_yn(q) for q in ['Did I say my own ideas first, before I looked anything up?',
  'Is every fact from outside my own life checked in a reliable source?',
  'Did I fix or remove every fact I could not check?',
  'Did I say “I think” or “maybe” where I was not sure?',
  'Do I want to publish this recording?'])
 +'<div class="note">Speak first; research afterward. The full workbook has two exercises for each topic, a final recording, and the sources.</div>',colors[4])

# Print styling. Body text is 9.4px = 7.05pt; the smallest text, the labels and the
# folio, is 8.8px = 6.6pt. Checkboxes are 14px = 0.146in (3.7mm) so a pen fits.
pm_css='''@page{size:2.75in 4.25in;margin:0}*{box-sizing:border-box}body{font-family:Geist,sans-serif;color:#19283a;font-size:9.4px;line-height:1.3;margin:0}
.page{width:2.75in;height:4.25in;padding:11px 12px 9px;display:flex;flex-direction:column;overflow:hidden;break-after:page}.page:last-child{break-after:auto}
.bar{flex:none;height:3px;margin-bottom:4px}.eyebrow{font-size:8.8px;font-weight:700;letter-spacing:.3px;color:#44566a;line-height:1.2}
h1{font-size:13px;line-height:1.14;margin:2px 0 3px}p{margin:0}
.lh{font-size:8.8px;font-weight:700;letter-spacing:.3px;color:#44566a;margin:3px 0 1px}
.eg{border-left:2px solid #c3d0d8;padding-left:6px}
.st{margin:2.5px 0 2.5px 12px;text-indent:-12px}
.toc{margin:1.5px 0}
.wlist{margin-top:3px}.wd{border-bottom:1px solid #d7e0e5;padding:3px 0}
.ck{display:flex;gap:5px;margin:1.5px 0}.cb{flex:none;width:14px;height:14px;border:1.25px solid #19283a;border-radius:2px;background:white;margin-top:0}
.yn{display:flex;gap:7px;margin:1.5px 0}.yn>.q{flex:1}.yn>.ck{flex:none;margin:0}
.note{border:1.5px dashed #879aa4;border-radius:9px;padding:5px 7px;margin:7px 0 0;background:#f1f6f5}
.folio{flex:none;margin-top:auto;padding-top:5px;font-size:8.8px;letter-spacing:.2px;color:#536477}'''
pm_html='<!doctype html><html><head><meta charset="utf-8"><title>Panda’s Podcast Pocket Card</title><style>'+pm_css+'</style></head><body>'+''.join(pm_pages)+'</body></html>'
(P/'pocketmod.html').write_text(pm_html,encoding='utf-8')
print('Wrote',len(pm_pages),'pocket-card pages')

# ===========================================================================
# PER-LESSON POCKETMODS
# ---------------------------------------------------------------------------
# Five more independent outputs: build/pocketmod-lesson-1.html ... -5.html. Each is
# one eight-page card for ONE topic, using the workbook's own exercise A and exercise B
# copy for that topic, word for word (the combined card above merges them and shortens
# them). Each lesson card is self-contained: it defines the words that lesson uses, and
# it carries the rules for Listen back and the Before-you-publish checklist.
#
# Page map, the same for every lesson:
#   1 cover and how to use      5 exercise B: Goal, Example, Try it
#   2 words and moves           6 exercise B: Listen back, Retry
#   3 exercise A: Goal, Example, Try it   7 Before you publish
#   4 exercise A: Listen back, Retry, the rules  8 notes
# Nothing above this section reads anything below it.
# ===========================================================================
LESSON_SLUGS=['chills','rules','memory','place','confidence']
# Words each lesson uses, in definition order. Each meaning uses only words defined above it.
# 'Move' needs 'Thought', so every lesson defines both.
LM_WORDS={
 'Recording':'is the sound file you make with your phone.',
 'Listener':'is a person who hears your recording. It can be you, later.',
 'Thought':'is one idea that you say from start to end.',
 'Detail':'is one small, exact thing: a sound, a place, or an action.',
 'Move':'is one small thing you do with your voice to help the listener follow your thought.',
 'Thread':'is one detail or question that you choose to follow.',
 'Opening':'is your first sentence or two.',
 'Signal word':'is a word such as “but”, “then again”, or “on the other hand”. You say it when your idea changes direction.',
 'Turn':'is the place where your idea changes direction. You mark it with a signal word.',
 'Landing':'is the sentence where you finish a thought. It often starts with “I think…”.',
 'Open question':'is a real question that you cannot answer yet.',
 'Retry':'means to record again with one change.'}
LM_MOVES={
 'MOMENT':'means you describe one small scene that a listener can picture. <i>Example:</i> “The music stopped, and the room went still.”',
 'FIND A THREAD':'means you choose one detail or question to follow. <i>Example:</i> “The part I want to follow is the sudden silence.”',
 'STAY WITH IT':'means you say two or more sentences about the same detail before you move on. <i>Example:</i> “That silence reminds me of waiting.”',
 'NAME THE TURN':'means you say a signal word when your idea changes direction. <i>Example:</i> “Then again, maybe it was the memory.”',
 'FIND A LANDING':'means you finish a thought with a sentence such as “For now, I think…”. <i>Example:</i> “For now, I think the waiting matters to me.”',
 'OPEN DOOR':'means you end with a real question that you cannot answer yet. <i>Example:</i> “What is it about that moment that makes me stop and listen?”'}
LM_TERMS=[
 ['Recording','Listener','Thought','Detail','Move','Thread','Opening','Retry'],
 ['Recording','Listener','Thought','Move','Signal word','Turn','Retry'],
 ['Recording','Listener','Thought','Detail','Move','Thread','Retry'],
 ['Recording','Listener','Thought','Detail','Move','Signal word','Turn','Retry'],
 ['Recording','Listener','Thought','Move','Signal word','Landing','Open question','Retry']]
LM_RULES=['Play the recording before you answer. If you do not play it, leave the boxes empty.',
 'Listen for words and ideas only. Do not judge your accent, speed, or pitch.',
 'A No answer is not a failure. It shows one thing to try next.']
LM_PUBLISH=['Did I say my own ideas first, before I looked anything up?',
 'Is every fact from outside my own life checked in a reliable source? A reliable source is a book or website by experts, or the original document.',
 'Did I fix or remove every fact that I could not check?',
 'Did I say “I think” or “maybe” where I was not sure?',
 'Do I want to publish this recording?']
def lm_build(i):
 topic,moves,exs=modules[i]
 n=i+1
 c=colors[i]
 mv=[m.strip() for m in moves.split(' and ')]
 lp=[]
 def lpage(kicker,title,body,col=c):
  k=len(lp)+1
  lp.append(f'<div class="page"><div class="bar" style="background:{col}"></div><div class="eyebrow">{kicker}</div><h1>{title}</h1>{body}'
   f'<div class="folio">PANDA · LESSON {n} · PAGE {k} OF 8</div></div>')
 # 1. Cover and how to use. Uses no workbook term: the words come on page 2.
 lpage(f'LESSON {n} OF 5 · POCKET CARD',topic,
  '<p>You talk about this idea for a few minutes. You record yourself with your phone. You play it back and answer yes or no questions. Then you try again. This is practice. It is not a test.</p>'
  +'<div class="lh">HOW TO USE THIS CARD</div>'
  +pm_steps(['Read page 2 first. It explains the words.',
   'Do Exercise A on pages 3 and 4.',
   'Do Exercise B on pages 5 and 6.',
   'Record yourself on your phone. Tick each step when you finish it.',
   'Play it back. Answer the Listen back questions.',
   'Try again on any day. You can use this card many times.',
   'Page 7 is for when you want to publish. Page 8 is for notes.'])
  +'<div class="note">These lists are for practice, not a script to read while you record. You can pause, use notes, or stop and come back another day.</div>')
 # 2. Words this lesson uses, then the two moves it practises.
 lpage('START HERE','Words in this lesson',
  '<div class="wlist">'+pm_words([(t,LM_WORDS[t]) for t in LM_TERMS[i]])+'</div>'
  +'<div class="lh">THE TWO MOVES IN THIS LESSON</div><div class="wlist">'+pm_words([(m,LM_MOVES[m]) for m in mv])+'</div>',colors[2])
 # 3-6. Exercise A and B, each over two pages: Goal/Example/Try it, then Listen back/Retry.
 for j,e in enumerate(exs):
  ec=colors[(i+j)%6]
  letter='AB'[j]
  name=e['title'].split(' / ',1)[1]
  lpage(f'LESSON {n} · EXERCISE {letter} · PART 1 OF 2',name,
   ''.join(f'<div class="lh">{label}</div>'+html for label,html in (
    ('GOAL',f'<p>{e["goal"]}</p>'),
    ('EXAMPLE','<div class="eg">'+''.join(f'<div><b>{lab}:</b> {txt}</div>' for lab,txt in e['example'])+'</div>'),
    ('TRY IT · RECORD YOURSELF',''.join(_ck(s,f'<b>{k}.</b> ') for k,s in enumerate(e['steps'],1))))),ec)
  rules=('<div class="lh">RULES FOR LISTEN BACK</div>'+pm_steps(LM_RULES)) if j==0 else '<div class="note">Play the recording before you answer. A No answer is not a failure. It shows one thing to try next.</div>'
  lpage(f'LESSON {n} · EXERCISE {letter} · PART 2 OF 2',f'Check it: {name}',
   ''.join(f'<div class="lh">{label}</div>'+html for label,html in (
    ('LISTEN BACK · PLAY IT FIRST',''.join(_yn(q) for q in e['listen'])),
    ('RETRY',f'<p>{e["retry"]}</p>')))+rules,ec)
 # 7. The publish checklist.
 lpage('BEFORE YOU PUBLISH','Before you publish',
  '<p>You never have to publish. If you want to, answer these questions about one recording.</p>'
  +''.join(_yn(q) for q in LM_PUBLISH)
  +'<div class="note">Speak first; research afterward. Say your own ideas before you look anything up.</div>',colors[4])
 # 8. Notes.
 lpage('NOTES','Notes',
  '<div class="lh">NOTES OR A PHRASE I WANT TO KEEP</div>'+lines(6)
  +'<div class="lh">ONE THING I WILL TRY NEXT</div>'+lines(4),colors[3])
 css=pm_css+'.lines div{height:21px;border-bottom:1px solid #91a0aa}'
 html=f'<!doctype html><html><head><meta charset="utf-8"><title>Panda’s Podcast Pocket Card: Lesson {n}</title><style>'+css+'</style></head><body>'+''.join(lp)+'</body></html>'
 (P/f'pocketmod-lesson-{n}.html').write_text(html,encoding='utf-8')
 return len(lp)
for _i in range(5): print('Wrote',lm_build(_i),'pages for lesson',_i+1)
