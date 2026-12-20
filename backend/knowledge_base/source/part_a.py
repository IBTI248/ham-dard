"""Knowledge-base notes, part A: coping skills, thinking patterns, feelings, life in Pakistan.

Edit here, then run:  .venv/bin/python -m knowledge_base.source.build
That regenerates knowledge_base/chunks/*.jsonl (the files the API reads).
Fields: id, title, tags (app emotions), text (shown to the LLM), ex (example user messages, used
only for search). Keep each note to one idea. Never add phone numbers other than the three in
app/data/helplines.json, medication names, or diagnoses.
"""

COPING = [
    dict(id="cope-001", title="Box breathing (4-4-4-4)", tags=["anxious", "stressed", "angry"],
         text="Box breathing calms the body's stress response. Breathe in through the nose for 4 counts, hold for 4, "
              "breathe out slowly for 4, hold for 4. Repeat 4 to 6 rounds. It works best when practised daily, not "
              "only in panic moments. Roman Urdu: 4 tak gin kar saans andar lein, 4 tak rokein, 4 tak aahista bahar "
              "nikaalein, 4 tak rokein. 4-6 dafa dohraein.",
         ex=["saans kaise control karun", "how do I calm down quickly", "dil bohat tez dhadak raha hai", "breathing exercise batao"]),
    dict(id="cope-002", title="5-4-3-2-1 grounding", tags=["anxious", "stressed", "hopeless"],
         text="Grounding brings attention back to the present when thoughts are racing. Name 5 things you can see, 4 "
              "you can touch, 3 you can hear, 2 you can smell and 1 you can taste. Say them slowly, out loud if "
              "possible. Roman Urdu: 5 cheezein jo nazar aa rahi hain, 4 jinhein chhoo sakte hain, 3 aawazein, 2 "
              "khushbuein, 1 zaiqa.",
         ex=["dimagh mein bohat kuch chal raha hai", "my thoughts are racing", "mujhe present mein kaise laaun", "grounding technique"]),
    dict(id="cope-003", title="Slow out-breath", tags=["anxious", "stressed", "angry"],
         text="Making the out-breath longer than the in-breath tells the nervous system it is safe. Breathe in for 4 "
              "counts and out for 6 to 8, as if blowing through a straw. Do this for 2 to 3 minutes. It can be done "
              "anywhere, even in an exam hall, without anyone noticing. Roman Urdu: saans 4 tak andar, 6-8 tak "
              "aahista bahar, jaise straw se phoonk rahe hon.",
         ex=["exam hall mein ghabrahat hoti hai", "quick way to relax in class", "saans phool rahi hai", "nervous before presentation"]),
    dict(id="cope-004", title="Progressive muscle relaxation", tags=["stressed", "anxious"],
         text="Stress keeps muscles tense without us noticing. Progressive muscle relaxation: tense one muscle group "
              "(fists, shoulders, face, legs) for 5 seconds, then let go for 10 seconds and notice the difference. "
              "Move slowly through the body. It helps before sleep and after a long day. Roman Urdu: ek ek hissa 5 "
              "second ke liye kass kar chhorein, aur farq mehsoos karein.",
         ex=["body mein bohat tension hai", "shoulders akre hue hain", "relax nahi ho pa raha", "how to relax my body before sleep"]),
    dict(id="cope-005", title="Cold water reset", tags=["angry", "anxious", "stressed"],
         text="When emotions feel too strong to think, a quick change in body temperature can help. Splash cold "
              "water on your face, or hold something cold for 30 seconds, while breathing slowly. This slows the "
              "heart rate within a minute and creates a pause before reacting. People with heart problems should "
              "check with a doctor first. Roman Urdu: thanda paani munh par daalein aur aahista saans lein.",
         ex=["gussa control se bahar hai", "I feel like I'm going to explode", "emotions bohat strong hain abhi", "foran calm hona hai"]),
    dict(id="cope-006", title="Moving the body to release stress", tags=["stressed", "angry", "anxious"],
         text="Stress hormones prepare the body to move. A brisk 10-minute walk, climbing stairs, or a few minutes "
              "of stretching uses up that energy and often lowers tension and anger. It does not need a gym. Even "
              "walking on the roof or in the gali counts. Roman Urdu: 10 minute tez chalna ya seerhiyan chadhna "
              "stress ko kam karta hai.",
         ex=["stress nikalne ka tareeqa", "I feel restless", "bechaini ho rahi hai", "kuch karne ka dil nahi bas tension hai"]),
    dict(id="cope-007", title="Self-soothing touch (butterfly hug)", tags=["anxious", "sad", "lonely"],
         text="Gentle touch can calm the body. In the butterfly hug, cross your arms over your chest with hands on "
              "the shoulders and tap left and right slowly, while breathing out gently. A hand on the heart or a warm "
              "cup of tea held in both hands also works. Roman Urdu: dono haath kandhon par rakh kar baari baari "
              "aahista thapkein aur saans lein.",
         ex=["mujhe sukoon chahiye", "I need comfort", "rona aa raha hai aur koi paas nahi", "how to comfort myself"]),
    dict(id="cope-008", title="Safe place imagery", tags=["anxious", "stressed", "sad"],
         text="Imagining a calm place can lower anxiety. Close your eyes and picture somewhere you felt safe: a "
              "grandparent's courtyard, a beach, a quiet room. Notice colours, sounds, smells and temperature. Stay "
              "for a few minutes and breathe slowly. With practice it becomes quicker to reach. Roman Urdu: kisi "
              "pur-sukoon jagah ka tasawwur karein, us ki aawazein aur khushbu mehsoos karein.",
         ex=["visualization exercise", "relax karne ka koi mental tareeqa", "I can't switch off my mind", "ankhen band kar ke kya karun"]),
    dict(id="cope-009", title="Self-soothing with the five senses", tags=["sad", "anxious", "lonely", "stressed"],
         text="On a hard day, comfort each sense on purpose: sight (a favourite photo, the sky), sound (calm music, "
              "naat or nasheed if meaningful to you), smell (attar, fresh air), taste (chai, a sweet), touch (a warm "
              "shower, a soft blanket). Small comforts do not solve the problem but help you get through the moment. "
              "Roman Urdu: aaj apni paanchon hiss ko kuch accha dein.",
         ex=["aaj ka din bohat bura tha", "how do I make myself feel a little better", "kuch acha mehsoos karna hai", "self care ideas"]),
    dict(id="cope-010", title="STOP skill", tags=["angry", "anxious", "stressed"],
         text="STOP helps avoid reacting in a way you regret. S: Stop, freeze for a moment. T: Take a breath. O: "
              "Observe what you feel and think, and what is happening. P: Proceed mindfully, choosing what will help "
              "most. Useful in arguments, before sending an angry message, or when panic starts. Roman Urdu: ruko, "
              "saans lo, dekho kya ho raha hai, phir soch samajh kar qadam uthao.",
         ex=["main gusse mein galat baat bol deta hoon", "I react too fast", "message bhejne se pehle kaise rukun", "impulsive ho jata hoon"]),
    dict(id="cope-011", title="Worry time", tags=["anxious", "stressed"],
         text="Scheduled worry time: choose 15 minutes at the same time each day to write down worries. When a worry "
              "comes at another time, note it and postpone it to worry time. Many worries feel smaller later. For "
              "each worry ask: can I do something about this? If yes, plan one step; if no, practise letting it "
              "pass. Roman Urdu: fikr ke liye roz 15 minute ka waqt rakhein.",
         ex=["sara din fikr karta rehta hoon", "I worry about everything", "tension se jaan nahi chhoot rahi", "how to stop worrying all the time"]),
    dict(id="cope-012", title="Problem solving in steps", tags=["stressed", "anxious", "hopeless"],
         text="When a problem feels too big, break it down: 1) describe the problem in one sentence, 2) list every "
              "possible option without judging, 3) note pros and cons of the best few, 4) choose one and plan the "
              "first small step, 5) try it and review. Writing it down turns a cloud of worry into a plan. Roman "
              "Urdu: masle ko likhein, saare hal sochein, ek chunein aur pehla chhota qadam uthaein.",
         ex=["samajh nahi aa raha kya karun", "I don't know how to fix this", "masla bohat bara lag raha hai", "help me make a decision"]),
    dict(id="cope-013", title="Expressive writing", tags=["sad", "angry", "stressed", "lonely", "hopeless"],
         text="Writing freely about feelings for 10 to 15 minutes, without worrying about spelling or who will read "
              "it, can reduce stress and make thoughts clearer. You can keep it, delete it or tear it up. The Ham-Dard "
              "journal is a private place for this. Roman Urdu: jo dil mein hai bas likh dein, koi nahi parhega.",
         ex=["dil ki baat kisi ko nahi bata sakta", "I have so much inside me", "kahan likhun apne feelings", "venting kaise karun"]),
    dict(id="cope-014", title="Riding out an urge", tags=["angry", "stressed", "sad"],
         text="Urges (to snap at someone, to scroll for hours, to smoke) rise, peak and fall like a wave, usually "
              "within 20 to 30 minutes. Instead of acting at once, notice where you feel the urge in your body, "
              "breathe, and delay for 10 minutes. Each time you ride it out, it gets easier. If the urge is to hurt "
              "yourself, please reach out to someone now or call Umang (0311-7786264). Roman Urdu: khwahish ek lehar "
              "ki tarah aati aur jaati hai, 10 minute ruk kar dekhein.",
         ex=["mujhse control nahi hota", "I keep doing things I regret", "phone ki aadat nahi chhoot rahi", "how to resist urges"]),
    dict(id="cope-015", title="Healthy distraction", tags=["anxious", "sad", "stressed"],
         text="Distraction is useful when a feeling is too strong to work on right now. Choose something absorbing "
              "that needs attention: a puzzle, cooking, cleaning one area, a game, drawing, calling a friend. Set a "
              "time (say 20 minutes) and come back to the problem later with a calmer mind. It becomes unhelpful only "
              "if it is used to avoid problems forever. Roman Urdu: thori dair ke liye dhyan kisi aur kaam mein "
              "lagaein, phir wapas aa kar sochein.",
         ex=["dhyan kaise hataun", "I need to stop thinking about it", "dimagh se baat nikal nahi rahi", "what can I do right now"]),
    dict(id="cope-016", title="Opposite action", tags=["sad", "anxious", "angry", "lonely"],
         text="Every emotion pushes us towards an action: sadness to withdraw, fear to avoid, anger to attack. When "
              "that action makes things worse, try the opposite on purpose: when sad, get up and do something small; "
              "when afraid of something safe, approach it gently; when angry, step back and speak calmly. Feelings "
              "often follow behaviour. Roman Urdu: jo jazba karwana chahta hai, jab woh nuqsan de to uska ulta karein.",
         ex=["bas kamre mein band rehna chahta hoon", "I keep avoiding everything", "kisi se milne ka dil nahi", "how to change my mood"]),
    dict(id="cope-017", title="Feet on the floor", tags=["anxious", "stressed"],
         text="A quick grounding skill for crowded or stressful places: press your feet firmly into the floor, feel "
              "the chair supporting you, and notice the weight of your body for 30 seconds. Name where you are and "
              "today's date to yourself. It brings the mind back from 'what if' to 'what is'. Roman Urdu: pairon ko "
              "zameen par mazbooti se rakhein aur jism ka wazan mehsoos karein.",
         ex=["mujhe lagta hai main kho raha hoon", "I feel spaced out", "crowd mein ghabra jata hoon", "feeling unreal"]),
]

THINKING = [
    dict(id="think-001", title="Catastrophising", tags=["anxious", "stressed", "hopeless"],
         text="Catastrophising means jumping to the worst possible outcome, e.g. 'If I fail this exam my whole life is "
              "ruined.' Helpful questions: What is the most likely outcome? What would I tell a friend who thought "
              "this? If the worst happened, how could I cope? Separating possible from probable lowers anxiety. Roman "
              "Urdu: 'Sab se bura kya ho sakta hai, aur sab se zyada mumkin kya hai?'",
         ex=["meri zindagi barbaad ho jaye gi", "everything will go wrong", "agar fail ho gaya to sab khatam", "I always expect the worst"]),
    dict(id="think-002", title="All-or-nothing thinking", tags=["sad", "hopeless", "stressed"],
         text="All-or-nothing (black-and-white) thinking sees things as total success or total failure: 'I made one "
              "mistake, so I'm useless.' Look for the grey area: what went partly right? What would a fair, balanced "
              "statement be? Words like always, never and completely are clues. Roman Urdu: 'Ek ghalati se poora "
              "insaan bekaar nahi ho jata.'",
         ex=["main kisi kaam ka nahi", "I ruin everything", "ek ghalati ki aur sab kharab", "either perfect or failure"]),
    dict(id="think-003", title="Mind reading", tags=["anxious", "lonely", "sad"],
         text="Mind reading is assuming we know what others think, usually something negative: 'Everyone thinks I'm "
              "boring.' Ask: what is the evidence? Is there another explanation? Could I check by asking? Roman Urdu: "
              "'Kya mujhe pakka pata hai ke woh yeh soch rahe hain, ya main andaaza laga raha/rahi hoon?'",
         ex=["sab mujhe pasand nahi karte", "everyone thinks I'm stupid", "usne reply nahi kiya shayad naraz hai", "log mere baare mein bura sochte hain"]),
    dict(id="think-004", title="Should statements and family expectations", tags=["stressed", "sad", "angry"],
         text="Rigid 'should' rules ('I should always make my parents proud', 'I must get top marks') create guilt and "
              "pressure. Try changing 'should' to 'I would like to' or 'I am trying to'. It is possible to respect "
              "family and izzat while also being kind to yourself about limits. Roman Urdu: 'Mujhe zaroor karna "
              "chahiye' ki jagah 'Main koshish kar raha/rahi hoon' kehna pressure kam karta hai.",
         ex=["mujhe har haal mein top karna hai", "I must not disappoint my parents", "mujhe aisa hona chahiye tha", "I always feel guilty"]),
    dict(id="think-005", title="Thought record", tags=["sad", "anxious", "hopeless", "angry"],
         text="A thought record has five steps: 1) the situation, 2) the feeling and how strong it is (0-100), 3) the "
              "automatic thought, 4) evidence for and against the thought, 5) a more balanced thought and how strong "
              "the feeling is now. Writing it down, even briefly, makes thoughts easier to examine. Roman Urdu: soch "
              "ko likh kar dekhna us ko parakhna aasaan banata hai.",
         ex=["apni soch kaise badlun", "how do I challenge negative thoughts", "CBT exercise batao", "negative soch se kaise niklun"]),
    dict(id="think-006", title="Fortune telling", tags=["anxious", "hopeless"],
         text="Fortune telling is predicting a bad future as if it were certain: 'I won't get admission anywhere', "
              "'Nothing will ever change.' The mind treats a guess as a fact. Ask: what has happened before in similar "
              "situations? What other outcomes are possible? Can I wait and see, and prepare in the meantime? Roman "
              "Urdu: mustaqbil ka andaaza haqeeqat nahi hota.",
         ex=["mujhe pata hai kuch acha nahi hoga", "I know I'll fail", "kabhi kuch nahi badlega", "I'll never get a job"]),
    dict(id="think-007", title="Labelling yourself", tags=["sad", "hopeless", "angry"],
         text="Labelling turns one event into a fixed identity: 'I failed the test' becomes 'I am a failure.' Labels "
              "are harsh and ignore everything else about you. Describe the behaviour instead of judging the whole "
              "person: 'I did badly on this test and I can learn from it.' Roman Urdu: 'Main nakaam hoon' nahi, "
              "'Is baar nateeja acha nahi aaya.'",
         ex=["main loser hoon", "I'm such a failure", "main bewaqoof hoon", "I'm worthless"]),
    dict(id="think-008", title="Personalisation and blame", tags=["sad", "anxious", "angry"],
         text="Personalisation means taking responsibility for things that are not fully in our control: 'My parents "
              "argue because of me.' Blame does the reverse, putting it all on others. Try a responsibility pie: list "
              "everything that contributed and give each a share. Usually your part is smaller than it feels. Roman "
              "Urdu: har cheez ki zimmedari sirf aap ki nahi hoti.",
         ex=["sab meri wajah se hua", "it's all my fault", "ghar mein larai meri wajah se hoti hai", "I blame myself for everything"]),
    dict(id="think-009", title="Overgeneralising", tags=["sad", "lonely", "hopeless"],
         text="Overgeneralising takes one event and makes it a rule: one rejection becomes 'Nobody will ever like me.' "
              "Look for exceptions: has anyone ever liked or helped you? Replace 'always' and 'never' with 'this "
              "time' or 'sometimes'. Roman Urdu: ek baar ka tajurba hamesha ka qanoon nahi.",
         ex=["mere saath hamesha aisa hota hai", "nobody ever likes me", "har dafa reject ho jata hoon", "this always happens to me"]),
    dict(id="think-010", title="Mental filter and discounting the positive", tags=["sad", "hopeless"],
         text="The mental filter notices only the negative and throws away the positive: ten compliments are "
              "forgotten, one criticism is replayed all night. Discounting the positive says 'That good result was "
              "just luck.' Try writing down good things alongside bad ones and treating both as real. Roman Urdu: "
              "achi baaton ko bhi utna hi sach maanein jitna buri baaton ko.",
         ex=["mujhe sirf buri baatein yaad rehti hain", "the good things don't count", "teacher ne ek baat boli wohi soch raha hoon", "I only see my mistakes"]),
    dict(id="think-011", title="Emotional reasoning", tags=["anxious", "sad", "hopeless"],
         text="Emotional reasoning means believing something is true because it feels true: 'I feel stupid, so I must "
              "be stupid', 'I feel anxious, so something bad will happen.' Feelings are real signals about how we "
              "are, not proof about the world. Ask: what are the facts, separate from the feeling? Roman Urdu: "
              "mehsoos hona aur sach hona ek cheez nahi.",
         ex=["mujhe lagta hai to sach hi hoga", "I feel like a burden so I must be one", "dil keh raha hai kuch bura hoga", "I feel ugly"]),
    dict(id="think-012", title="Comparison", tags=["sad", "stressed", "hopeless"],
         text="Comparing ourselves to others, especially to their best moments, almost always leaves us feeling behind. "
              "We compare our inside to their outside. Compare yourself to where you were a year ago instead, and "
              "notice that everyone moves at a different pace. Roman Urdu: doosron se nahi, apne pichle saal se "
              "muqabla karein.",
         ex=["sab mujhse aage nikal gaye", "everyone is doing better than me", "cousin ki job lag gayi meri nahi", "I feel left behind"]),
    dict(id="think-013", title="Overthinking and rumination", tags=["anxious", "sad", "stressed"],
         text="Rumination is going over the same thoughts again and again without reaching a solution. Ask: am I "
              "solving a problem or just replaying it? If replaying, shift attention to an absorbing activity (a "
              "puzzle, a walk, a task with your hands) for 15 minutes. Writing thoughts down once can also help the "
              "mind let go. Roman Urdu: ek hi baat baar baar sochna hal nahi deta.",
         ex=["overthinking bohat karta hoon", "I can't stop thinking about it", "raat bhar sochta rehta hoon", "dimagh band nahi hota"]),
    dict(id="think-014", title="Questions that test a thought", tags=["sad", "anxious", "hopeless", "angry"],
         text="Useful questions for any upsetting thought: What is the evidence for and against it? Is there another "
              "way to see this? What would I tell a friend in the same situation? What is the effect of believing "
              "this thought? What is one small thing I can do about it? The aim is a balanced view, not forced "
              "positivity. Roman Urdu: kya is soch ka saboot hai? Agar dost ke saath hota to main usse kya kehta?",
         ex=["meri soch sahi hai ya ghalat", "how do I know if my thought is true", "positive kaise sochun", "negative thoughts help"]),
    dict(id="think-015", title="Perfectionism", tags=["stressed", "anxious", "sad"],
         text="Perfectionism sets standards so high that nothing feels good enough, which leads to stress, "
              "procrastination and burnout. Try 'good enough' on purpose for low-stakes tasks, set a time limit, and "
              "notice that the result is usually fine. High standards are healthy; impossible ones are not. Roman "
              "Urdu: har kaam perfect hona zaroori nahi, 'kaafi acha' bhi acha hai.",
         ex=["mujhe har cheez perfect chahiye", "nothing I do is good enough", "kaam shuru hi nahi karta jab tak perfect na ho", "I'm never satisfied"]),
    dict(id="think-016", title="Behavioural experiments", tags=["anxious", "lonely"],
         text="A behavioural experiment tests a fearful prediction in real life. Write the prediction ('If I speak in "
              "class, everyone will laugh'), how strongly you believe it (0-100), then try a small version and record "
              "what actually happened. Results usually shrink the fear more than arguing with it. Roman Urdu: apne "
              "darr ko chhote tajurbe se aazmaein.",
         ex=["mujhe class mein bolne se darr lagta hai", "how to face my fear", "darr ko kaise khatam karun", "I avoid things that scare me"]),
]

FEELINGS = [
    dict(id="feel-001", title="What anxiety is", tags=["anxious"],
         text="Anxiety is the body's alarm system preparing to face danger: fast heartbeat, tight chest, sweating, "
              "stomach upset, restlessness. It is useful in real danger but can switch on for exams, interviews or "
              "uncertain situations. It is not dangerous in itself, and it goes down when we stop avoiding and use "
              "calming skills. Roman Urdu: ghabrahat jism ka alarm hai; yeh takleef deh hai lekin khatarnak nahi.",
         ex=["mujhe har waqt ghabrahat rehti hai", "why do I feel anxious for no reason", "pait mein ajeeb sa hota hai tension mein", "what is anxiety"]),
    dict(id="feel-002", title="Panic attacks", tags=["anxious"],
         text="A panic attack is a sudden rush of intense fear with a racing heart, breathlessness, dizziness or "
              "shaking. It is very uncomfortable but usually passes within 10 to 20 minutes. Helpful steps: remind "
              "yourself 'this is panic, it will pass', breathe out slowly (longer out-breath than in-breath), and "
              "ground yourself with 5-4-3-2-1. If symptoms are new or you have chest pain, see a doctor.",
         ex=["mujhe laga main mar jaunga dil itna tez tha", "panic attack aa raha hai", "I can't breathe and my heart is racing", "saans nahi aa rahi ghabrahat se"]),
    dict(id="feel-003", title="Low mood and depression", tags=["sad", "hopeless"],
         text="Everyone has sad days. Depression is different: low mood or loss of interest most of the day, nearly "
              "every day, for two weeks or more, often with sleep or appetite changes, tiredness, guilt and poor "
              "concentration. It is common and treatable, not a weakness. If this sounds familiar, talking to a "
              "doctor or psychologist is a good step. Roman Urdu: do hafte se zyada udaasi ho to madad lena zaroori hai.",
         ex=["kya mujhe depression hai", "I've felt sad for weeks", "kisi cheez mein dil nahi lagta", "nothing makes me happy anymore"]),
    dict(id="feel-004", title="Hopelessness", tags=["hopeless", "sad"],
         text="Hopelessness is a feeling, not a fact about the future. Depression narrows thinking so that only "
              "negative outcomes seem possible. It can help to recall a past difficulty that did improve, and to focus "
              "on the next small step rather than the whole future. If hopelessness includes thoughts of not wanting "
              "to live, talking to someone right away is important: Umang helpline 0311-7786264.",
         ex=["koi umeed nahi", "what's the point of anything", "kuch theek nahi hoga", "I've given up"]),
    dict(id="feel-005", title="Stress and burnout", tags=["stressed", "hopeless"],
         text="Stress is the response to demands that feel bigger than our resources. Short stress can motivate; long "
              "stress without recovery leads to burnout: exhaustion, feeling detached or cynical, and getting less "
              "done despite trying harder. Recovery needs real rest, fewer demands where possible, and support, not "
              "just pushing harder. Roman Urdu: musalsal thakan aur kisi cheez ki parwah na rehna burnout ki nishani hai.",
         ex=["main thak gaya hoon har cheez se", "I'm burnt out", "kaam ka bojh bohat hai", "I'm exhausted all the time"]),
    dict(id="feel-006", title="Loneliness", tags=["lonely", "sad"],
         text="Loneliness is common, especially in new cities, hostels or busy homes where nobody seems to listen. "
              "Small steps help: send one message to someone you used to be close to, join one group or class "
              "activity, or spend time where people are around (a library, mosque, park). Quality matters more than "
              "number of friends. Roman Urdu: ek purane dost ko aaj ek message bhejna bhi qadam hai.",
         ex=["main akela hoon", "I feel so alone", "koi baat karne wala nahi", "I have no one to talk to"]),
    dict(id="feel-007", title="Understanding and managing anger", tags=["angry", "stressed"],
         text="Anger often covers other feelings like hurt, fear or feeling disrespected, and it rises quickly before "
              "we think. Notice early signs (heat, clenched jaw, fast heartbeat). Pause: step away for a few minutes, "
              "breathe slowly, and only then decide what to say. Use 'I feel ... when ... because ...' instead of "
              "blame. Roman Urdu: gussa aaye to pehle 10 tak ginein ya kuch dair ke liye jagah badal lein.",
         ex=["mujhe bohat gussa aata hai", "I lose my temper easily", "gusse mein cheezein tor deta hoon", "how to control anger"]),
    dict(id="feel-008", title="Grief and loss", tags=["sad", "lonely", "hopeless"],
         text="Grief after losing someone (or a relationship, home or dream) comes in waves: sadness, anger, guilt, "
              "numbness, even relief. There is no right way or timetable. It helps to talk about the person, keep "
              "simple routines, and accept support. If grief stays overwhelming for many months or stops you "
              "functioning, a counsellor can help. Roman Urdu: gham ki koi muqarrar muddat nahi; is ke baare mein baat "
              "karna madad karta hai.",
         ex=["abbu ka inteqal ho gaya", "I lost someone close to me", "dadi ki yaad bohat aati hai", "how do I deal with grief"]),
    dict(id="feel-009", title="Guilt and shame", tags=["sad", "hopeless"],
         text="Guilt says 'I did something wrong'; shame says 'I am wrong.' Guilt can be useful: it points to repair "
              "(apologise, make amends, learn). Shame tends to make us hide and attack ourselves. Ask: what would "
              "repair look like here? Then treat yourself as someone who made a mistake, not someone who is a "
              "mistake. Roman Urdu: ghalati maan kar sudharna, apne aap ko sazaa dene se behtar hai.",
         ex=["mujhe bohat guilt hai", "I feel ashamed of myself", "maine bohat bura kiya", "I can't forgive myself"]),
    dict(id="feel-010", title="Feeling numb or empty", tags=["hopeless", "sad"],
         text="Sometimes after long stress or sadness, people feel nothing at all: empty, flat or disconnected. "
              "Numbness is often the mind protecting itself from overload. Gentle steps help: small physical "
              "activities, being around others, noticing small sensations. If emptiness lasts for weeks, or comes "
              "with thoughts of not wanting to live, please talk to a professional. Roman Urdu: kuch mehsoos na hona "
              "bhi ek tarah ki thakan hai.",
         ex=["mujhe kuch mehsoos nahi hota", "I feel empty inside", "andar se khaali khaali lagta hai", "I feel nothing"]),
    dict(id="feel-011", title="Social anxiety", tags=["anxious", "lonely"],
         text="Social anxiety is a strong fear of being judged or embarrassed: avoiding speaking in class, phone calls, "
              "gatherings or eating in front of others. Avoidance brings short relief but keeps the fear alive. Small, "
              "repeated steps help most: ask one question in class, greet one person, stay a little longer at an "
              "event. Roman Urdu: logon se milne ka darr chhote chhote qadmon se kam hota hai.",
         ex=["logon ke saamne bolne se darr lagta hai", "I'm scared of being judged", "shaadi mein jaana mushkil lagta hai", "phone call karne se ghabrata hoon"]),
    dict(id="feel-012", title="Low self-esteem", tags=["sad", "hopeless"],
         text="Low self-esteem is a harsh overall view of yourself, often learned from criticism or comparison. It is "
              "kept going by focusing on flaws and dismissing strengths. Try listing three things you did well each "
              "day, asking a trusted person what they value in you, and doing things you care about even before you "
              "feel confident. Roman Urdu: apni khoobiyon ko bhi ginein, sirf kamiyon ko nahi.",
         ex=["mujh mein koi khoobi nahi", "I hate myself", "main kisi se acha nahi", "I have no confidence"]),
    dict(id="feel-013", title="Naming emotions", tags=["okay", "sad", "anxious", "angry", "stressed"],
         text="Putting a feeling into words ('I feel disappointed', 'I feel left out') reduces its intensity. Emotions "
              "are signals about what matters to us: anger about unfairness, anxiety about something important, "
              "sadness about loss. Try being specific and rating the feeling 0-10. Roman Urdu: jazbe ko naam dein: "
              "'mujhe mayoosi ho rahi hai', 'mujhe nazar andaaz mehsoos ho raha hai.'",
         ex=["pata nahi mujhe kya ho raha hai", "I don't know what I feel", "ajeeb sa lag raha hai", "mixed feelings"]),
    dict(id="feel-014", title="Crying and showing feelings", tags=["sad"],
         text="Crying is a normal way the body releases stress and pain, for everyone, men included. Sayings like "
              "'mard ko dard nahi hota' push boys and men to hide feelings, which often turns into anger, isolation "
              "or burnout. Letting feelings out, with someone you trust or alone, is healthy. Roman Urdu: rona "
              "kamzori nahi; jazbaat dabana zyada nuqsan deta hai.",
         ex=["larkon ko rona nahi chahiye", "is it okay to cry", "rona aa raha hai lekin rok raha hoon", "men don't cry"]),
    dict(id="feel-015", title="Feeling overwhelmed", tags=["stressed", "anxious"],
         text="Overwhelm happens when everything feels urgent at once. Get it out of your head: write down every task, "
              "then circle only what truly must happen today. Pick the smallest next step and do just that. Ask for "
              "help or more time where possible. Roman Urdu: saare kaam likh lein, aaj sirf zaroori ko chunein aur "
              "pehla chhota qadam uthaein.",
         ex=["sab kuch ek saath ho raha hai", "I'm overwhelmed", "samajh nahi aa raha kahan se shuru karun", "too much on my plate"]),
    dict(id="feel-016", title="Jealousy and envy", tags=["angry", "sad"],
         text="Envy (wanting what someone else has) and jealousy (fearing to lose someone to another) are normal "
              "feelings, not proof that you are a bad person. They often point to something you value. Ask: what does "
              "this feeling tell me I want? Is there a step towards it? Acting on envy, by putting others down, "
              "usually backfires. Roman Urdu: hasad ka jazba batata hai ke aap ko kya chahiye.",
         ex=["mujhe dost se jealousy hoti hai", "I feel jealous and hate it", "uski kamyabi se dil jalta hai", "envy feelings"]),
    dict(id="feel-017", title="Intrusive thoughts", tags=["anxious"],
         text="Almost everyone sometimes has sudden, unwanted thoughts that feel shocking or opposite to their values. "
              "Having such a thought does not mean you want it or will act on it. Fighting the thought often makes it "
              "come back more; noticing it ('just a thought') and letting it pass works better. If thoughts are "
              "constant and lead to rituals or great distress, a psychologist can help. Roman Urdu: ajeeb khayal aana "
              "aap ki niyat nahi.",
         ex=["mujhe ajeeb ganday khayal aate hain", "I have scary thoughts I don't want", "aise khayal kyun aate hain", "unwanted thoughts"]),
]

LIFE = [
    dict(id="life-001", title="Exam and study stress", tags=["stressed", "anxious"],
         text="For exam stress: break study into 25-minute blocks with 5-minute breaks; start with the easiest topic to "
              "build momentum; sleep 7-8 hours because memory is consolidated during sleep; avoid comparing "
              "preparation with classmates. One exam is one part of life, not the whole of it. Roman Urdu: 25 minute "
              "parhai, 5 minute break. Neend qurbaan na karein.",
         ex=["exams ki bohat tension hai", "I can't focus on studying", "paper sar par hai aur kuch yaad nahi", "exam stress"]),
    dict(id="life-002", title="Results day", tags=["anxious", "sad", "stressed"],
         text="Waiting for results can be harder than the exam. Plan the day: be with someone supportive, avoid "
              "refreshing the site every minute, and decide in advance how you will speak to yourself if results "
              "are disappointing. A result measures one exam on one day, not your worth or your whole future. There "
              "are always next steps: rechecking, supplementary exams, other programmes. Roman Urdu: nateeja aap ki "
              "qeemat tay nahi karta.",
         ex=["kal result hai darr lag raha hai", "my results were bad", "number kam aaye ghar walay kya kahenge", "result anxiety"]),
    dict(id="life-003", title="Entry tests and admission rejection", tags=["sad", "hopeless", "stressed"],
         text="Not getting into the hoped-for medical, engineering or university programme is painful, especially "
              "after months of preparation and family hopes. Allow yourself to feel disappointed. Then list real "
              "options: another attempt, a related programme, a different university, a different field. Many people "
              "find fulfilling careers by a different route than planned. Roman Urdu: ek darwaza band hua hai, raasta "
              "khatam nahi hua.",
         ex=["MDCAT mein admission nahi hua", "I didn't get into university", "entry test clear nahi hua", "sab ke admission ho gaye mera nahi"]),
    dict(id="life-004", title="Career choice and parents' wishes", tags=["stressed", "sad", "angry"],
         text="Many young people feel pushed toward careers their parents choose. Parents usually want security and "
              "respect for you; you may want meaning and fit. Prepare for a calm conversation: show you have "
              "researched your choice (jobs, income, path), acknowledge their worries, and look for middle ground or "
              "a trial period. A respected relative or teacher can sometimes help mediate. Roman Urdu: walidain ke "
              "darr ko samjhein aur apni tayyari ke saath baat karein.",
         ex=["ammi abbu doctor banana chahte hain mera dil nahi", "my parents won't let me choose my career", "ghar walay meri field nahi maan rahe", "career confusion"]),
    dict(id="life-005", title="Failing or repeating a year", tags=["sad", "hopeless"],
         text="Failing a subject or repeating a year feels like the end of the world, especially when friends move "
              "ahead. It is a setback, not a final judgment. Look honestly at what got in the way (health, stress, "
              "study methods, the wrong field) and change one thing. Many successful people failed exams along the "
              "way. Roman Urdu: fail hona rukawat hai, anjaam nahi.",
         ex=["main fail ho gaya", "I have to repeat the year", "supply aa gayi", "sab dost aage chale gaye"]),
    dict(id="life-006", title="Job hunting and unemployment", tags=["stressed", "hopeless", "sad"],
         text="Searching for work, with rejection after rejection, wears down confidence. Rejection is usually about "
              "competition and fit, not your worth. Keep a routine, set small daily targets (two applications, one "
              "skill to practise), ask for feedback, and use your network: teachers, relatives, alumni. Look after "
              "sleep and mood during the search, because it can take time. Roman Urdu: har rejection aap ki nakami "
              "nahi; roz chhota target rakhein.",
         ex=["job nahi mil rahi", "so many rejections", "berozgaari se pareshan hoon", "interview mein reject ho gaya"]),
    dict(id="life-007", title="Financial pressure at home", tags=["stressed", "anxious", "hopeless"],
         text="Money worries at home (fees, bills, debts) create constant stress, and young people often feel guilty or "
              "responsible. Focus on what is in your control: a simple budget, asking about scholarships, fee "
              "instalments or part-time work, and honest talk with family. Worrying alone at night rarely helps; "
              "planning with someone does. Roman Urdu: paison ki fikr baant kar aur plan bana kar kam hoti hai.",
         ex=["ghar mein paison ki tangi hai", "can't afford fees", "abbu par bohat bojh hai", "money problems"]),
    dict(id="life-008", title="Rishta and marriage pressure", tags=["stressed", "angry", "sad"],
         text="Pressure about rishtas, marriage age or a proposal you are unsure about can be very stressful. It helps "
              "to be clear with yourself first: what do you want, and what are your concerns? Then speak calmly to "
              "the family member most likely to listen, and ask for time to decide. You have the right to a say in "
              "your own marriage. Roman Urdu: apni marzi ke baare mein sukoon se aur waqt maang kar baat karein.",
         ex=["ghar walay shaadi ka pressure daal rahe hain", "I'm not ready for marriage", "rishta pasand nahi", "family forcing me to marry"]),
    dict(id="life-009", title="Joint family stress", tags=["stressed", "angry", "lonely"],
         text="Living in a joint family can mean little privacy, many opinions, and conflict between relatives. Find "
              "small private spaces and times (a walk, early morning, headphones), choose which battles matter, and "
              "speak to one person directly rather than through others. Remember you cannot control everyone, only "
              "your own responses. Roman Urdu: joint family mein apne liye thora sa waqt aur jagah nikaalein.",
         ex=["ghar mein privacy nahi", "too many people interfering in my life", "chachi taaya ki baatein", "joint family problems"]),
    dict(id="life-010", title="Log kya kahenge (fear of what people will say)", tags=["anxious", "stressed"],
         text="Worry about 'log kya kahenge' (what will people say) can control choices about studies, marriage, "
              "clothes and even seeking help. It helps to ask: whose opinion actually affects my life? Will this "
              "matter in five years? Most people are busy with their own lives. Respecting family is important, and "
              "so is living by your own values. Roman Urdu: log baatein karte hain aur bhool jaate hain; zindagi aap "
              "ki hai.",
         ex=["log kya kahenge", "I'm scared of what relatives will think", "khandan mein baatein banengi", "society pressure"]),
    dict(id="life-011", title="Being compared with cousins and siblings", tags=["sad", "angry", "stressed"],
         text="Being compared with a cousin or sibling ('Dekho, woh kitna acha kar raha hai') hurts and can damage "
              "self-esteem. Often family say it hoping to motivate. You can calmly tell them how it affects you: 'When "
              "you compare me, I feel discouraged, not motivated.' Your path and pace are your own. Roman Urdu: har "
              "insaan ka raasta aur raftaar alag hai.",
         ex=["ammi har waqt cousin se compare karti hain", "my parents compare me to my sibling", "bhai ko zyada pyaar milta hai", "comparison at home"]),
    dict(id="life-012", title="New city, hostel and homesickness", tags=["lonely", "sad", "anxious"],
         text="Moving away for university or work brings freedom but also homesickness, loneliness and unfamiliar "
              "routines. It usually eases over the first months. Help it along: keep a regular call with home, set up "
              "a small routine, say yes to a few invitations, and find one familiar comfort (food, prayer, music). "
              "Roman Urdu: hostel ki shuru mein udaasi aam hai; roz ka routine aur naye log madad karte hain.",
         ex=["hostel mein dil nahi lagta", "I miss home so much", "naye shehar mein koi nahi jaanta", "homesick"]),
    dict(id="life-013", title="Social media and comparison", tags=["sad", "lonely", "anxious"],
         text="Social media shows highlights, not real lives, so scrolling often leaves people feeling behind, left "
              "out or anxious. Notice how you feel after using each app. Try turning off notifications, setting app "
              "timers, unfollowing accounts that make you feel worse, and keeping the phone away at night. Roman "
              "Urdu: Instagram par sab ki zindagi perfect lagti hai, asal mein aisa nahi hota.",
         ex=["Instagram dekh kar bura lagta hai", "social media makes me feel bad", "sab enjoy kar rahe hain main nahi", "phone addiction"]),
    dict(id="life-014", title="Procrastination", tags=["stressed", "anxious", "sad"],
         text="Procrastination is usually about avoiding an uncomfortable feeling (boredom, fear of failing), not "
              "laziness. Make starting easy: work for just 5 minutes, break the task into tiny steps, remove the phone "
              "from the room, and reward yourself after. Starting badly is better than not starting. Roman Urdu: sirf "
              "5 minute ke liye shuru karein; aksar aage chalta rehta hai.",
         ex=["kaam taalta rehta hoon", "I keep procrastinating", "parhne baithta hoon to phone utha leta hoon", "no motivation to study"]),
    dict(id="life-015", title="Work stress and difficult bosses", tags=["stressed", "angry"],
         text="Long hours, unclear expectations or a difficult boss can follow you home. Clarify priorities in writing, "
              "take short breaks during the day, keep some time after work truly off, and keep a record if treatment "
              "is unfair. Talk to a trusted colleague, and if stress is affecting your health, it is reasonable to "
              "consider other options over time. Roman Urdu: kaam ke baad ka waqt apne liye rakhein.",
         ex=["boss bohat tang karta hai", "office stress", "kaam ghar tak peecha karta hai", "toxic workplace"]),
    dict(id="life-016", title="Bullying and ragging", tags=["sad", "anxious", "angry", "lonely"],
         text="Bullying, in person or online, is never your fault. Keep evidence (screenshots, dates), stay near "
              "supportive people, and report it to a teacher, university administration or another trusted adult. "
              "Online, block and report the account. If you are ever threatened with harm, contact emergency "
              "services (1122 or 115) and tell someone at once. Roman Urdu: bullying aap ki ghalati nahi; saboot "
              "rakhein aur kisi bare ko batain.",
         ex=["class mein mera mazaaq urate hain", "I'm being bullied", "online harassment ho rahi hai", "seniors tang karte hain"]),
    dict(id="life-017", title="Gender expectations", tags=["stressed", "angry", "sad"],
         text="Girls may face limits on studies, work or going out; boys may feel pressure to be the strong provider "
              "and never show weakness. These expectations can feel unfair and heavy. It helps to name the pressure, "
              "find allies inside the family, take small realistic steps toward your goals, and connect with others "
              "who understand. Roman Urdu: jo umeedein bojh lagti hain un ke baare mein kisi hamdard se baat karein.",
         ex=["larki hone ki wajah se allow nahi karte", "as the eldest son I have to support everyone", "mujhe job karne nahi dete", "pressure to be the man of the house"]),
    dict(id="life-018", title="Uncertainty about the future", tags=["anxious", "stressed", "hopeless"],
         text="Worry about the future (jobs, the economy, going abroad, what comes after graduation) is common among "
              "young Pakistanis. The future cannot be known, but it can be prepared for. Separate what you can "
              "influence (skills, applications, savings, a plan B) from what you cannot, and put energy into the "
              "first. Roman Urdu: mustaqbil ka pata nahi, lekin tayyari ki ja sakti hai.",
         ex=["future ka kya hoga", "I'm scared about my future", "bahar jaun ya yahan rahun", "is mulk mein kya rakha hai"]),
]
