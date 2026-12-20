"""Knowledge-base notes, part B: relationships, faith and culture, getting help, wellbeing.
Same format and rules as part_a.py."""

RELATIONSHIPS = [
    dict(id="rel-001", title="Talking to family about feelings", tags=["lonely", "stressed", "sad"],
         text="Opening up to family can feel hard because of stigma. Choose a calm time and one person you trust most. "
              "Start small: 'I've been feeling very stressed lately and want to talk.' Describe how you feel and what "
              "would help, rather than using clinical labels. If family is not supportive, a friend, teacher or "
              "counsellor can be another source of support. Roman Urdu: 'Ammi, kuch dinon se main bohat pareshan "
              "hoon, aap se baat karni hai.'",
         ex=["ghar walon ko kaise bataun", "how do I tell my parents I'm struggling", "ammi abbu nahi samjhenge", "family se baat karni hai"]),
    dict(id="rel-002", title="Assertive communication", tags=["angry", "stressed", "sad"],
         text="Assertiveness means expressing your needs clearly and respectfully, between being passive (staying "
              "silent) and aggressive (attacking). A simple formula: 'I feel ... when ... because ... Could we ...?' "
              "Keep your voice calm, talk about one issue at a time, and listen to the reply. Roman Urdu: 'Mujhe bura "
              "lagta hai jab ... kyunke ... Kya hum ... kar sakte hain?'",
         ex=["main apni baat keh nahi pata", "how do I stand up for myself", "sab mujh par hukam chalate hain", "I can't express myself"]),
    dict(id="rel-003", title="Boundaries and saying no", tags=["stressed", "angry"],
         text="Boundaries protect your time, energy and wellbeing. Saying no can feel rude in a culture of hospitality "
              "and respect for elders, but a polite no is possible: 'I'd like to help, but I can't this week.' You "
              "don't need long explanations. People may be surprised at first; clear, kind boundaries usually improve "
              "relationships. Roman Urdu: 'Mazrat, is dafa main nahi kar sakta/sakti' kehna bad-tameezi nahi.",
         ex=["main kisi ko na nahi keh sakta", "people take advantage of me", "sab kaam mujh par daal dete hain", "how to set boundaries"]),
    dict(id="rel-004", title="Conflict with parents", tags=["angry", "sad", "stressed"],
         text="Arguments with parents often repeat because both sides feel unheard. Before the next talk, try to "
              "understand their worry behind the rule. Choose a calm time, start by acknowledging their view, then "
              "share yours. If it heats up, pause and continue later. Respect and disagreement can exist together. "
              "Roman Urdu: pehle unki fikr samjhein, phir apni baat narmi se rakhein.",
         ex=["abbu se har roz larai hoti hai", "my parents and I always fight", "ammi meri koi baat nahi sunti", "conflict at home"]),
    dict(id="rel-005", title="Friendship problems and feeling left out", tags=["lonely", "sad", "angry"],
         text="Being left out of plans or drifting from a friend hurts. Before assuming the worst, check: is there "
              "another explanation? Consider talking directly: 'I noticed we haven't talked much, is everything okay?' "
              "Friendships change over time, and it is okay to invest more in people who show up for you. Roman Urdu: "
              "dost se seedha aur narmi se baat karna andaazon se behtar hai.",
         ex=["dost mujhe ignore kar rahe hain", "my friends left me out", "best friend badal gaya", "group mein koi mujhe shamil nahi karta"]),
    dict(id="rel-006", title="Breakups and heartbreak", tags=["sad", "lonely", "hopeless"],
         text="A breakup can hurt like grief, with sadness, anger, sleeplessness and replaying memories, and in "
              "Pakistan it can be harder because it often has to be kept secret. Allow the feelings, limit checking "
              "their profiles, lean on a trusted friend, and keep basic routines. The intensity does fade with time. "
              "Roman Urdu: dil tootne ka dard waqt ke saath kam hota hai; abhi apna khayal rakhein.",
         ex=["mera breakup ho gaya", "dil toot gaya hai", "she left me", "I can't stop thinking about my ex"]),
    dict(id="rel-007", title="Supporting a friend who is struggling", tags=["stressed", "sad", "anxious"],
         text="To support a friend: listen more than you talk, don't rush to fix or judge, and say what you notice "
              "('You seem low lately, I'm here.'). Offer practical help and encourage professional support if things "
              "are serious. Look after yourself too: you can be a support without being their only one. Roman Urdu: "
              "dost ki baat bina tokay suniye aur usse batain ke aap saath hain.",
         ex=["mera dost depression mein hai", "how can I help my friend", "dost bohat pareshan hai kya karun", "my sister is struggling"]),
    dict(id="rel-008", title="If someone talks about suicide", tags=["anxious", "sad", "stressed"],
         text="If a friend talks about wanting to die, take it seriously. Ask directly and calmly whether they are "
              "thinking of suicide; asking does not put the idea in their head. Listen, stay with them if they are in "
              "danger, and help them contact Umang (0311-7786264) or emergency services (1122 / 115). Don't promise "
              "to keep it secret: tell a trusted adult. Roman Urdu: aisi baat ko raaz na rakhein; madad dilwaein.",
         ex=["mere dost ne kaha woh marna chahta hai", "my friend is suicidal what do I do", "behen khud ko nuqsan pohanchane ki baat karti hai", "someone I know wants to die"]),
    dict(id="rel-009", title="Apologising and repairing", tags=["sad", "angry"],
         text="A good apology names what you did, acknowledges how it affected the other person, and says what you "
              "will do differently, without 'but' or excuses. Then give them time. Repairing after conflict "
              "strengthens relationships more than avoiding conflict does. Roman Urdu: 'Mujhse ghalati hui, mujhe "
              "afsos hai ke aap ko takleef hui. Aage dhyan rakhunga/rakhungi.'",
         ex=["maafi kaise mangun", "I hurt my friend and want to fix it", "larai ke baad baat kaise shuru karun", "how to apologize"]),
    dict(id="rel-010", title="Feeling misunderstood", tags=["lonely", "sad", "angry"],
         text="Feeling that no one understands you is painful and common, especially across generations. Sometimes "
              "people do not understand because they have not been told clearly, and sometimes they cannot. Try "
              "explaining with a specific example, find at least one person who 'gets' you (a friend, sibling, "
              "teacher, online group), and write things down for yourself. Roman Urdu: kam az kam ek aisa insaan "
              "dhoondein jo aap ko samjhe.",
         ex=["koi mujhe nahi samajhta", "nobody understands me", "ghar walay meri feelings nahi samajhte", "I feel invisible"]),
    dict(id="rel-011", title="Unsafe or abusive relationships", tags=["anxious", "sad", "hopeless"],
         text="No one deserves to be hit, threatened, controlled or humiliated, at home or in a relationship. Abuse is "
              "never the victim's fault. If you are in danger now, call 1122 or 115 or go to a safe person. Otherwise, "
              "tell a trusted adult, keep important phone numbers and documents somewhere safe, and plan where you "
              "could go if needed. Umang (0311-7786264) can also listen. Roman Urdu: zulm bardasht karna zaroori nahi; "
              "kisi bharose wale ko batain.",
         ex=["ghar mein mujhe maarte hain", "my partner controls me", "I don't feel safe at home", "shohar tang karta hai"]),
    dict(id="rel-012", title="Making new friends", tags=["lonely"],
         text="Friendships grow from repeated, small contact: the same class, club, gym, masjid or online community "
              "week after week. Start with small talk and a question, follow up next time, and suggest something "
              "simple (chai, studying together). It takes time, and that is normal, not a sign that something is "
              "wrong with you. Roman Urdu: baar baar milne se dosti banti hai; chhoti si baat se shuru karein.",
         ex=["naye dost kaise banaun", "I don't have friends", "university mein koi dost nahi bana", "how to make friends"]),
]

FAITH = [
    dict(id="faith-001", title="Sabr and acceptance", tags=["hopeless", "sad", "stressed"],
         text="Some situations cannot be changed quickly. Acceptance means acknowledging the situation and the "
              "feeling without fighting it, while still taking care of yourself. For users who value faith, sabr "
              "(patience) can be a source of strength; it does not mean suffering silently or not asking for help. "
              "Roman Urdu: sabr ka matlab chup chaap bardasht karna nahi; madad maangna bhi theek hai.",
         ex=["sabr kaise karun", "I can't accept what happened", "Allah ne mere saath aisa kyun kiya", "how to have patience"]),
    dict(id="faith-002", title="Tawakkul and effort", tags=["anxious", "stressed"],
         text="For many Muslims, tawakkul (trust in God) brings peace about outcomes that are out of our hands. It is "
              "traditionally paired with effort: do your part fully, then let go of controlling the result. This "
              "matches a CBT idea: focus on what you can influence, and practise accepting what you cannot. Roman "
              "Urdu: apni puri koshish karein, nateeja Allah par chhor dein.",
         ex=["nateeja meri pohanch mein nahi", "I've done my best but I'm still anxious", "tawakkul kaise karun", "results ki fikr"]),
    dict(id="faith-003", title="Faith and seeking help", tags=["sad", "hopeless", "anxious"],
         text="Mental health problems are not a sign of weak faith or a punishment. Just as people pray and also see a "
              "doctor for a physical illness, it is fine to pray and also see a counsellor or psychiatrist. Many "
              "religious scholars encourage seeking treatment. Roman Urdu: dua aur ilaaj dono saath chal sakte hain; "
              "pareshani kamzor imaan ki nishani nahi.",
         ex=["kya depression kamzor imaan ki wajah se hai", "people say I should just pray more", "namaz parhta hoon phir bhi udaas hoon", "is therapy against religion"]),
    dict(id="faith-004", title="Prayer and remembrance as calming practices", tags=["anxious", "stressed", "sad"],
         text="For those who find meaning in them, salah, dua and zikr can be calming: slow, repeated words, steady "
              "breathing and a moment of stillness. Wudu with cool water can also feel refreshing. These can sit "
              "alongside other coping skills. People of all beliefs can use quiet reflection or meditation in a "
              "similar way. Roman Urdu: zikr ke saath aahista saans lena dil ko sukoon de sakta hai.",
         ex=["dil ko sukoon kaise mile", "dua se dil halka hota hai", "spiritual way to calm down", "zikr se sukoon"]),
    dict(id="faith-005", title="Spiritual guilt", tags=["sad", "anxious", "hopeless"],
         text="Some people feel their distress means God is angry with them, or worry constantly about being "
              "sinful. These thoughts can become very heavy. Most traditions emphasise mercy and forgiveness. Talking "
              "to a kind, knowledgeable scholar and to a counsellor can both help. Constant religious fears with "
              "repeated checking or rituals can also be a treatable anxiety problem. Roman Urdu: Allah ki rehmat ka "
              "darwaza khula hai; is bojh ke baare mein kisi se baat karein.",
         ex=["mujhe lagta hai Allah mujhse naraz hai", "I feel like a bad Muslim", "gunah ka bohat darr lagta hai", "waswase aate hain"]),
]

HELP = [
    dict(id="help-001", title="When to seek professional help", tags=["sad", "hopeless", "anxious", "stressed", "lonely", "angry"],
         text="Consider talking to a counsellor, psychologist or doctor if low mood or anxiety lasts more than two "
              "weeks, affects studies, work, sleep or eating, or if you are using substances to cope. University "
              "counselling centres are often free. Seeking help is a sign of strength. Umang (0311-7786264) offers "
              "free, confidential support. Ham-Dard is a first step, not a replacement for professional care.",
         ex=["kya mujhe doctor ke paas jana chahiye", "do I need therapy", "kab professional help leni chahiye", "is my problem serious"]),
    dict(id="help-002", title="Psychologist, psychiatrist and counsellor", tags=["anxious", "sad"],
         text="A psychiatrist is a medical doctor who can diagnose and, when needed, prescribe medicine. A clinical "
              "psychologist assesses problems and provides talking therapies such as CBT. A counsellor (for example at "
              "a university) offers support and guidance for everyday difficulties. A GP or family doctor can be a "
              "first stop and can refer you. Roman Urdu: psychiatrist doctor hota hai, psychologist baat chaat ke "
              "zariye ilaaj karta hai.",
         ex=["psychologist aur psychiatrist mein kya farq hai", "who should I see", "therapist kaun hota hai", "kis doctor ke paas jaun"]),
    dict(id="help-003", title="What a first therapy session is like", tags=["anxious"],
         text="A first session is mostly talking: what brings you, how long it has been going on, your background and "
              "goals. You can share at your own pace and ask questions about confidentiality, cost and the plan. It is "
              "normal to feel nervous. If the therapist is not a good fit, it is okay to try someone else. Roman "
              "Urdu: pehli session mein zyada tar baat chaat hoti hai; jitna chahein utna batain.",
         ex=["therapy mein kya hota hai", "I'm scared to go to therapy", "pehli baar psychologist ke paas ja raha hoon", "what will they ask me"]),
    dict(id="help-004", title="Finding help in Pakistan", tags=["sad", "anxious", "hopeless"],
         text="Options include: your university or college counselling centre (often free), psychiatry or psychology "
              "departments at government and teaching hospitals, private clinical psychologists and psychiatrists, "
              "online therapy services, and Umang's free helpline (0311-7786264). A family doctor can also guide you. "
              "If cost is a barrier, ask about sliding fees or hospital clinics. Roman Urdu: university counselling "
              "aur sarkari hospital ka psychiatry department achi shuruaat hain.",
         ex=["Pakistan mein therapist kahan milega", "therapy is too expensive", "free counselling kahan hai", "where can I get help"]),
    dict(id="help-005", title="Stigma and fear of being called 'pagal'", tags=["anxious", "sad", "lonely"],
         text="Fear of being called 'pagal' or of rishta and reputation problems stops many people from seeking help. "
              "Mental health conditions are as real and common as diabetes or asthma, and treatment is confidential. "
              "You decide whom to tell. Seeking help early usually means faster recovery. Roman Urdu: zehni sehat ka "
              "ilaaj karwana pagalpan nahi, samajhdari hai.",
         ex=["log mujhe pagal samjhenge", "I'm ashamed to see a psychiatrist", "rishte par asar parega", "what if someone finds out"]),
    dict(id="help-006", title="Questions about medicine", tags=["anxious"],
         text="Questions about whether to take, change or stop any medicine must go to a doctor or psychiatrist, not "
              "an app. Never start or stop psychiatric medicine on your own or take someone else's. It is fine to ask "
              "your doctor about side effects, how long it takes to work and alternatives. Ham-Dard cannot give "
              "medicine advice. Roman Urdu: dawai ke baare mein sirf doctor se mashwara karein.",
         ex=["kya mujhe dawai leni chahiye", "can I stop my medicine", "neend ki goli le sakta hoon", "antidepressant ke baare mein batao"]),
    dict(id="help-007", title="Making a personal safety plan", tags=["hopeless", "sad"],
         text="A safety plan is written in a calm moment, for use in a crisis. It lists: my warning signs; things I "
              "can do to calm myself; people and places that help me feel better; people I can ask for help; "
              "professional contacts and helplines (Umang 0311-7786264, 1122, 115); and how to make my surroundings "
              "safer. Keep it on your phone and share it with someone you trust. Roman Urdu: mushkil waqt ke liye "
              "pehle se ek plan likh kar rakhein.",
         ex=["mushkil waqt ke liye kya plan banaun", "how to stay safe when I feel really bad", "safety plan kya hai", "I sometimes feel very unsafe"]),
    dict(id="help-008", title="Urges to self-harm", tags=["hopeless", "sad", "angry"],
         text="Self-harm is often a way to cope with overwhelming pain, and it deserves care, not judgment. If you "
              "feel the urge, tell someone you trust or call Umang (0311-7786264). Some people get through the urge "
              "by delaying it, holding ice, going to a place with other people, or intense exercise. If you have "
              "already hurt yourself and it is serious, call 1122 or 115 right away. Roman Urdu: aap akele nahi; abhi "
              "kisi se baat karein.",
         ex=["mujhe khud ko hurt karne ka dil karta hai", "I cut myself sometimes", "khud ko nuqsan pohanchana", "how to stop self harm"]),
    dict(id="help-009", title="What Ham-Dard can and cannot do", tags=["okay", "anxious"],
         text="Ham-Dard is an AI companion. It can listen, suggest coping skills and help you understand your "
              "feelings, in Roman Urdu or English. It cannot diagnose, prescribe, or replace a counsellor, doctor or "
              "emergency service. Chats are not stored as text. For serious or lasting problems, please also reach "
              "out to people and professionals. Roman Urdu: Ham-Dard ek pehla qadam hai, doctor ya counsellor ka "
              "badal nahi.",
         ex=["kya tum insaan ho", "are you a therapist", "meri baatein kahin save hoti hain", "can you diagnose me"]),
]

WELLBEING = [
    dict(id="well-001", title="Behavioural activation for low mood", tags=["sad", "hopeless", "lonely"],
         text="When mood is low we stop doing things, which lowers mood further. Behavioural activation breaks this "
              "cycle: pick one small, easy activity that used to bring pleasure or a sense of achievement (a "
              "10-minute walk, tea with a family member, tidying one shelf) and schedule it for a specific time today. "
              "Action often comes before motivation. Roman Urdu: chhota sa kaam pehle, mood baad mein behtar hota hai.",
         ex=["kuch karne ka dil nahi karta", "I have no energy to do anything", "bas lete rehna chahta hoon", "how to get motivated"]),
    dict(id="well-002", title="Gratitude practice (shukr)", tags=["sad", "okay", "happy", "hopeless"],
         text="Writing down three specific good things each day, and why they happened, is linked with better mood "
              "over time. They can be small: a good cup of chai, a kind message, finishing a task. For many Pakistani "
              "users this connects with shukr (gratitude). Gratitude does not mean ignoring problems; it widens "
              "attention to include what is going right. Roman Urdu: aaj ki 3 achi baatein likhein.",
         ex=["shukr kaise karun", "gratitude exercise", "kuch acha nahi lagta", "how to feel more positive"]),
    dict(id="well-003", title="Self-compassion", tags=["sad", "hopeless", "anxious"],
         text="Self-compassion means speaking to yourself the way you would speak to a close friend who is "
              "struggling. Notice harsh self-talk ('I'm so stupid') and try a kinder version ('This is hard, and I'm "
              "doing my best'). Self-compassion is linked with more motivation, not less. Roman Urdu: apne aap se "
              "waise baat karein jaise kisi pyaare dost se karte.",
         ex=["main khud par bohat sakht hoon", "I'm too hard on myself", "khud ko maaf nahi kar pata", "be kind to myself"]),
    dict(id="well-004", title="Celebrating good moments", tags=["happy", "okay"],
         text="When things are going well, it helps to notice why: what did you do that helped? Savouring good "
              "moments (pausing to fully notice them, sharing them with someone) strengthens positive emotions and "
              "builds resilience for harder days. Roman Urdu: achay lamhon ko mehsoos karein aur kisi ke saath share "
              "karein.",
         ex=["aaj bohat acha din tha", "I got good news", "main bohat khush hoon", "result acha aaya"]),
    dict(id="well-005", title="Sleep habits", tags=["stressed", "anxious", "sad"],
         text="Sleep habits that help: a fixed wake-up time every day, no phone 30 to 60 minutes before bed, no tea, "
              "coffee or energy drinks after the afternoon, and keeping the bed for sleep. If you cannot sleep after "
              "about 20 minutes, get up, do something calm in dim light, and return when sleepy. Roman Urdu: neend na "
              "aaye to bistar par karwatein badalne ke bajaye uth kar koi pur-sukoon kaam karein.",
         ex=["neend nahi aati", "I can't sleep at night", "raat bhar jaagta rehta hoon", "insomnia"]),
    dict(id="well-006", title="Daily routine", tags=["sad", "stressed", "hopeless"],
         text="A simple routine gives the day shape when mood or motivation is low: regular times to wake, eat, study "
              "or work, move, and rest. Start with two anchors (a fixed wake-up time and one daily walk) and build "
              "from there. Routine reduces the number of decisions and makes good habits automatic. Roman Urdu: din "
              "ka ek seedha sa routine banaein, do cheezon se shuru karein.",
         ex=["meri zindagi mein koi routine nahi", "my days have no structure", "sara din bekaar guzar jata hai", "how to make a routine"]),
    dict(id="well-007", title="Physical activity and mood", tags=["sad", "stressed", "anxious"],
         text="Regular movement is one of the most reliable ways to lift mood and reduce anxiety. It does not have to "
              "be intense: 20 to 30 minutes of walking most days helps. Choose something you can enjoy and repeat, "
              "such as cricket with friends, walking after Maghrib, cycling or home exercises. Roman Urdu: roz 20-30 "
              "minute chalna bhi mood behtar karta hai.",
         ex=["exercise se kya farq parta hai", "how to feel better physically", "body bohat sust hai", "should I go for a walk"]),
    dict(id="well-008", title="Food, water and caffeine", tags=["stressed", "anxious", "sad"],
         text="Skipping meals, dehydration and too much caffeine (many cups of chai, coffee or energy drinks) can "
              "worsen anxiety, irritability and tiredness. Try regular meals, water through the day, and cutting "
              "caffeine after the afternoon. Changes are small but add up. Roman Urdu: khana waqt par, paani zyada, "
              "aur shaam ke baad chai kam.",
         ex=["main bohat chai peeta hoon", "energy drinks se neend nahi aati", "khana chhor deta hoon tension mein", "diet and mood"]),
    dict(id="well-009", title="Phone and screen breaks", tags=["anxious", "stressed", "sad"],
         text="Constant notifications keep the mind on alert. Try phone-free times (the first hour after waking, meals, "
              "the hour before bed), turning off non-essential notifications, and replacing some scrolling with "
              "something offline. Notice how your mood changes after a day with less screen time. Roman Urdu: subah "
              "ka pehla ghanta aur sone se pehle ka ghanta phone ke baghair.",
         ex=["phone chhorna mushkil hai", "I'm on my phone all day", "screen time bohat zyada hai", "scrolling for hours"]),
    dict(id="well-010", title="Time outside and sunlight", tags=["sad", "stressed"],
         text="Daylight and fresh air support mood and sleep rhythms. Spend some time outside each day, ideally in the "
              "morning: a walk in a park, sitting on the roof, or tea in the courtyard. Green spaces and trees are "
              "especially restful. Roman Urdu: subah ki dhoop mein thori dair baithna mood aur neend dono ke liye "
              "acha hai.",
         ex=["sara din kamre mein band rehta hoon", "I never go outside", "bahar jaane ka dil nahi", "fresh air"]),
    dict(id="well-011", title="Setting small goals", tags=["stressed", "hopeless", "okay"],
         text="Big goals feel overwhelming; small, specific ones get done. Make goals specific, measurable, achievable, "
              "relevant and time-bound: not 'study more' but 'revise one chapter for 30 minutes after Asr today.' "
              "Tick them off and notice progress. Roman Urdu: 'zyada parhna' nahi, 'aaj Asr ke baad 30 minute ek "
              "chapter.'",
         ex=["goals kaise banaun", "I never finish what I start", "plan banana hai", "how to be productive"]),
    dict(id="well-012", title="Living by your values", tags=["hopeless", "sad", "okay"],
         text="Values are what matter most to you: family, learning, faith, kindness, honesty, creativity. When life "
              "feels pointless, reconnecting with values gives direction even when feelings are low. Pick one value "
              "and one small action that expresses it today, for example calling a grandparent if family matters to "
              "you. Roman Urdu: aap ke liye sab se zaroori kya hai? Aaj us ke liye ek chhota kaam karein.",
         ex=["zindagi ka koi maqsad nahi lagta", "I feel lost", "mujhe nahi pata mujhe kya chahiye", "what should I do with my life"]),
    dict(id="well-013", title="Kindness and helping others", tags=["sad", "lonely", "okay"],
         text="Small acts of kindness (helping a sibling with homework, checking on a neighbour, volunteering, giving "
              "sadqa) boost mood for the giver too and build connection. They work best when done freely, not out "
              "of guilt. Roman Urdu: kisi ke liye chhoti si neki apna dil bhi halka karti hai.",
         ex=["main kisi ke kaam ka nahi", "I want to feel useful", "doosron ki madad", "volunteer"]),
    dict(id="well-014", title="Hobbies and creativity", tags=["sad", "stressed", "okay"],
         text="Hobbies give rest from pressure and a sense of being yourself, not just a student or worker. Return to "
              "something you once enjoyed (drawing, cooking, poetry, gardening, a sport, a game) for even 15 minutes "
              "a few times a week. It is not a waste of time; it is recovery. Roman Urdu: koi shauq dobara shuru "
              "karein, yeh waqt ka zaya nahi.",
         ex=["mere paas koi hobby nahi", "I've stopped enjoying things", "free time mein kya karun", "boring life"]),
    dict(id="well-015", title="Rest without guilt", tags=["stressed", "hopeless"],
         text="Many people feel guilty resting, as if they must always be productive. Rest is part of performance, not "
              "the opposite of it: the mind and body need recovery to function. Plan real breaks and protect them, "
              "and notice that work often goes better afterwards. Roman Urdu: aaraam karna sustee nahi, zaroorat hai.",
         ex=["aaraam karun to guilt hota hai", "I feel lazy when I rest", "chhutti ka din bhi kaam mein guzar jata hai", "I never take breaks"]),
    dict(id="well-016", title="Tracking mood and progress", tags=["okay", "happy", "sad"],
         text="Logging your mood each day (as in the Ham-Dard mood check-in and journal) helps you spot patterns: what "
              "days are harder, what activities help, how sleep affects you. Looking back also shows progress that is "
              "easy to miss day to day. Roman Urdu: roz mood likhne se pata chalta hai kya cheez madad karti hai.",
         ex=["mood track kaise karun", "how am I doing overall", "journal likhne ka faida", "patterns in my mood"]),
]
