# -*- coding: utf-8 -*-
"""Rihla Saeeda — every Arabic item the course teaches or recycles.

key: (arabic, easy romanisation, English, 中文)
Arabic is written the way Saudis text each other (no vowel marks); the dialect voice model reads it as is.
House rules carried over from the learner's own class: one word + one very short phrase, masculine forms,
street words over textbook words, English only.
"""

# ---- words the learner has met in class (weeks 1-3 + food) ------------------------------------
KNOWN = {
 "salaam":      ("السلام عليكم", "as-salaamu alaykum", "Peace be upon you — hello", "你好（愿你平安）"),
 "wsalaam":     ("وعليكم السلام", "wa alaykum as-salaam", "And peace upon you — the reply", "也愿你平安（回应）"),
 "hala":        ("هلا", "hala", "Hi", "嗨，你好"),
 "halawallah":  ("هلا والله", "hala wallah", "Heyyy, welcome!", "哎呀，欢迎欢迎"),
 "shukran":     ("شكرا", "shukran", "Thank you", "谢谢"),
 "lashukran":   ("لا شكرا", "laa, shukran", "No, thank you", "不用了，谢谢"),
 "afwan":       ("عفوا", "afwan", "You're welcome", "不客气"),
 "lawsamaht":   ("لو سمحت", "law samaht", "Excuse me / please", "劳驾 / 麻烦你"),
 "inshallah":   ("ان شاء الله", "inshallah", "God willing", "但愿如此"),
 "hamdulillah": ("الحمد لله", "alhamdulillah", "Thank God — I'm good", "感谢真主（挺好的）"),
 "tamaam":      ("تمام", "tamaam", "OK / perfect", "好的 / 没问题"),
 "kullutamaam": ("كله تمام", "kullu tamaam", "Everything's fine", "一切都好"),
 "yalla":       ("يلا", "yalla", "Let's go", "走吧"),
 "khalaas":     ("خلاص", "khalaas", "Done / that's it", "好了 / 就这样"),
 "eeh":         ("ايه", "eeh", "Yes", "是 / 对"),
 "laa":         ("لا", "laa", "No", "不"),
 "mumkin":      ("ممكن", "mumkin", "Possible / may I?", "可以吗"),
 "abgha":       ("ابغى", "abgha", "I want", "我想要"),
 "wesh": ("وش؟", "wesh", "What?", "什么"),
 "weshhatha": ("وش هذا؟", "wesh hatha?", "What is this?", "这是什么？"),
 "ween": ("وين؟", "ween", "Where?", "哪里"),
 "mata": ("متى؟", "mata", "When?", "什么时候"),
 "leesh": ("ليش؟", "leesh", "Why?", "为什么"),
 "kam": ("كم؟", "kam", "How many / how much?", "多少"),
 "bikam": ("بكم هذا؟", "bikam hatha?", "How much is this?", "这个多少钱？"),
 "mafee":       ("ما في", "maa fee", "There isn't any", "没有"),
 "alheen":      ("الحين", "al-heen", "Now", "现在"),
 "alyoom":      ("اليوم", "al-yoom", "Today", "今天"),
 "bukra":       ("بكرة", "bukra", "Tomorrow", "明天"),
 "baad":        ("بعد", "ba'd", "After", "之后"),
 "gabl":        ("قبل", "gabl", "Before", "之前"),
 "saaa":        ("ساعة", "saa'a", "Hour / o'clock", "小时 / 点钟"),
 "mawid":       ("موعد", "maw'id", "Appointment", "约定的时间"),
 "indimawid":   ("عندي موعد", "indi maw'id", "I have an appointment", "我有个约"),
 "ijtimaa":     ("اجتماع", "ijtimaa'", "Meeting", "会议"),
 "mataijtimaa": ("متى الاجتماع؟", "mata al-ijtimaa'?", "When is the meeting?", "会议什么时候？"),
 "mushkila":    ("مشكلة", "mushkila", "Problem", "问题"),
 "mafeemushkila": ("ما في مشكلة", "maa fee mushkila", "No problem", "没问题"),
 "sahh":        ("صح", "sahh", "Right / correct", "对"),
 "waadih":      ("واضح", "waadih", "Clear", "清楚"),
 "najtami":     ("ممكن نجتمع بكرة", "mumkin najtami' bukra?", "Can we meet tomorrow?", "明天可以开个会吗？"),
 "mooya":       ("موية", "mooya", "Water", "水"),
 "gahwa":       ("قهوة", "gahwa", "Coffee", "咖啡"),
 "lahm":        ("لحم", "lahm", "Meat", "肉"),
 "dajaaj":      ("دجاج", "dajaaj", "Chicken", "鸡肉"),
 "kharoof":     ("خروف", "kharoof", "Lamb", "羊肉"),
 "samak":       ("سمك", "samak", "Fish", "鱼"),
 "alhisaab":    ("الحساب", "al-hisaab", "The bill", "账单"),
 "alhisaablaw": ("الحساب لو سمحت", "al-hisaab, law samaht", "The bill, please", "麻烦结账"),
 "bukrainsh":   ("بكرة ان شاء الله", "bukra, inshallah", "Tomorrow, God willing", "明天吧，但愿"),
 "abghagahwa":  ("ابغى قهوة", "abgha gahwa", "I want coffee", "我要咖啡"),
 "mumkinmooya": ("ممكن موية؟", "mumkin mooya?", "Could I have water?", "可以给我水吗？"),
}

# ---- new in this course, by chapter ------------------------------------------------------------
NEW = {
 # 1
 "hayyak": ("حياك الله", "hayyaak allah", "Welcome — God greet you", "欢迎（真主问候你）"),
 "ismi":        ("اسمي سعيد", "ismi Saeed", "My name is Saeed", "我叫 Saeed"),
 "minasseen":   ("انا من الصين", "ana min as-seen", "I'm from China", "我来自中国"),
 "maassalaama": ("مع السلامة", "ma'a s-salaama", "Goodbye — go in safety", "再见（一路平安）"),
 "sibha":       ("سبحة", "sibha", "Prayer beads", "念珠"),
 # 2
 "keefalhaal": ("كيف الحال؟", "keef al-haal?", "How are you?", "你好吗？"),
 "bkhair":      ("بخير الحمد لله", "bi-khair, alhamdulillah", "Fine, thank God", "挺好的，感谢真主"),
 "abshir":      ("ابشر", "abshir", "Consider it done", "包在我身上"),
 "alfundug":    ("الفندق", "al-fundug", "The hotel", "酒店"),
 "weenalfundug": ("وين الفندق؟", "ween al-fundug?", "Where is the hotel?", "酒店在哪？"),
 "maadri":      ("ما ادري", "maa adri", "I don't know", "我不知道"),
 # 3
 "tfaddal":     ("تفضل", "tfaddal", "Here you go / after you", "请 / 给你"),
 "tamr":        ("تمر", "tamr", "Dates", "椰枣"),
 "hilu":        ("حلو", "hilu", "Sweet / lovely", "甜 / 真好"),
 "bass":        ("بس", "bass", "Enough / only / but", "够了 / 只是 / 但是"),
 "shaay": ("شاهي", "shaahi", "Tea", "茶"),
 "shaaywalla": ("شاهي ولا قهوة؟", "shaahi walla gahwa?", "Tea or coffee?", "茶还是咖啡？"),
 "bassshukran": ("بس شكرا", "bass, shukran", "That's enough, thank you", "够了，谢谢"),
 # 4
 "sabaahalkhair": ("صباح الخير", "sabaah al-khair", "Good morning", "早上好"),
 "sabaahannoor":  ("صباح النور", "sabaah an-noor", "Good morning — the reply", "早上好（回应）"),
 "almaktab":    ("المكتب", "al-maktab", "The office", "办公室"),
 "mafhimt":     ("ما فهمت", "maa fihimt", "I didn't understand", "我没听懂"),
 "marrathaanya": ("مرة ثانية", "marra thaanya", "One more time", "再说一遍"),
 "shwayshway":  ("شوي شوي", "shway shway", "Slowly, slowly", "慢一点"),
 "mafhimtmarra": ("ما فهمت. مرة ثانية لو سمحت", "maa fihimt. marra thaanya, law samaht", "I didn't understand. Once more, please", "我没听懂，麻烦再说一遍"),
 # 5
 "jooaan":      ("جوعان", "joo'aan", "Hungry", "饿了"),
 "anajooaan":   ("انا جوعان", "ana joo'aan", "I'm hungry", "我饿了"),
 "latheeth":    ("لذيذ", "latheeth", "Delicious", "好吃"),
 "kabsa":       ("كبسة", "kabsa", "Kabsa — spiced rice with meat", "Kabsa 手抓饭"),
 "alahsaabi":   ("على حسابي", "ala hsaabi", "It's on me", "我请客"),
 "wallah":      ("والله", "wallah", "Really / I swear", "真的 / 我发誓"),
 "wallahlatheeth": ("والله لذيذ", "wallah latheeth", "Really delicious", "真的好吃"),
 # 6
 "yameen":      ("يمين", "yameen", "Right", "右"),
 "yasaar":      ("يسار", "yasaar", "Left", "左"),
 "seeda":       ("سيدا", "seeda", "Straight ahead", "直走"),
 "hina":        ("هنا", "hina", "Here", "这里"),
 "hinalaw":     ("هنا لو سمحت", "hina, law samaht", "Here, please", "麻烦停这里"),
 "baeed":       ("بعيد", "ba'eed", "Far", "远"),
 "gareeb":      ("قريب", "gareeb", "Near", "近"),
 # 7
 "waahid":      ("واحد", "waahid", "One", "一"),
 "ithneen":     ("اثنين", "ithneen", "Two", "二"),
 "thalaatha":   ("ثلاثة", "thalaatha", "Three", "三"),
 "riyaal":      ("ريال", "riyaal", "Riyal", "里亚尔"),
 "ghaali":      ("غالي", "ghaali", "Expensive", "贵"),
 "marra":       ("مرة", "marra", "Very", "非常"),
 "marraghaali": ("مرة غالي", "marra ghaali", "Very expensive", "太贵了"),
 "marrahilu":   ("مرة حلو", "marra hilu", "Really lovely", "非常好"),
 # 8
 "nuss":        ("نص", "nuss", "Half", "一半"),
 "nusssaudi":   ("انا نص سعودي", "ana nuss saudi", "I'm half Saudi", "我是半个沙特人"),
 "yateek":      ("يعطيك العافية", "ya'teek al-'aafya", "God give you strength — thanks for your work", "辛苦了"),
 "allahyaafeek": ("الله يعافيك", "allah y'aafeek", "And to you — the reply", "也祝你安康（回应）"),
 "taabaan":     ("تعبان", "ta'baan", "Tired", "累了"),
 "anataabaan":  ("انا تعبان شوي", "ana ta'baan shway", "I'm a little tired", "我有点累"),
 # 9
 "indi":        ("عندي", "indi", "I have", "我有"),
 "indiijtimaa": ("عندي اجتماع", "indi ijtimaa'", "I have a meeting", "我有个会"),
 "maindi":      ("ما عندي وقت", "maa indi wagt", "I don't have time", "我没时间"),
 "mashghool":   ("مشغول", "mashghool", "Busy", "忙"),
 "anamashghool": ("انا مشغول اليوم", "ana mashghool al-yoom", "I'm busy today", "我今天很忙"),
 "albait":      ("البيت", "al-bait", "The house / home", "家"),
 # 10
 "alkhamees":   ("يوم الخميس", "yoom al-khamees", "Thursday", "星期四"),
 "alyoomalkhamees": ("اليوم الخميس", "al-yoom al-khamees", "Today is Thursday", "今天星期四"),
 "indana": ("عندنا", "indina", "At our place / we have", "在我们家"),
 "taarif": ("تعرف؟", "ta'rif?", "Do you know (him)?", "你认识吗？"),
 "sadeegi": ("صاحبي", "saahbi", "My friend", "我的朋友"),
 "baytibaytak": ("بيتي بيتك", "baiti baitik", "My house is your house", "我家就是你家"),
 # 11
 "baarid": ("برد", "bard", "Cold — it's cold out", "冷（天气冷）"),
 "allaila":     ("الليلة", "al-laila", "Tonight", "今晚"),
 "mabsoot": ("مستانس", "mistaanis", "Happy", "开心"),
 "anamabsoot": ("انا مستانس", "ana mistaanis", "I'm happy", "我很开心"),
 "mashkoor":    ("مشكور", "mashkoor", "Thank you — warmly", "多谢（更有人情味）"),
 "hadiyya":     ("هذي هدية", "hathi hadiyya", "This is a gift", "这是一份礼物"),
 "allahyhayyeek": ("الله يحييك", "allah yhayyeek", "God greet you too — the reply to welcome", "也欢迎你（对“欢迎”的回应）"),
 # 12
 "tsharrafna":  ("تشرفنا", "tsharrafna", "Honoured to meet you", "幸会"),
 "allahyihfathak": ("الله يحفظك", "allah yihfathik", "God protect you", "愿真主保佑你"),
 "fiamaanillah": ("في امان الله", "fi amaan illah", "Goodbye — in God's keeping", "再见（愿真主保佑）"),
 "rihlasaeeda": ("رحلة سعيدة", "rihla sa'eeda", "Have a happy journey", "旅途愉快"),
 "hathisibhatak": ("هذي سبحتك", "hathi sibhatik", "These are your beads", "这是您的念珠"),
}

# ---- heard, not drilled: how the neighbours say it ---------------------------------------------
EAR = {
 "shoo":        ("شو", "shoo", "What? — in Amman", "什么（安曼说法）"),
 "hallaa":      ("هلأ", "halla'", "Now — in Amman", "现在（安曼说法）"),
 "biddi":       ("بدي", "biddi", "I want — in Amman", "我想要（安曼说法）"),
 "shhaalak": ("شحالك؟", "shhaalak?", "How are you? — in the Emirates", "你好吗（阿联酋说法）"),
 "waayid":      ("وايد", "waayid", "A lot / very — in the Emirates", "很多 / 非常（阿联酋说法）"),
 "heeh":        ("هيه", "heeh", "Yes — in the Emirates", "是（阿联酋说法）"),
}

LEX = {}
LEX.update(KNOWN); LEX.update(NEW); LEX.update(EAR)
