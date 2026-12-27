# -*- coding: utf-8 -*-
"""Rihla Saeeda, season 2 — "My friend Yasser". key: (arabic, romanisation, English, 中文)
Small on purpose: about forty items, each heard many times. Words come from the learner's own class (weeks 1-3),
from season 1, and from the way a Saudi friend actually writes and talks to him."""
KNOWN = {
 "salaam":      ("السلام عليكم", "as-salaamu alaykum", "Peace be upon you", "你好（愿你平安）"),
 "wsalaam":     ("وعليكم السلام", "wa alaykum as-salaam", "And peace upon you", "也愿你平安"),
 "shukran":     ("شكرا", "shukran", "Thank you", "谢谢"),
 "afwan":       ("عفوا", "afwan", "You're welcome", "不客气"),
 "tamaam":      ("تمام", "tamaam", "OK / perfect", "好的"),
 "inshallah":   ("ان شاء الله", "inshallah", "God willing", "但愿如此"),
 "bkhair":      ("بخير الحمد لله", "bi-khair, alhamdulillah", "Fine, thank God", "挺好的，感谢真主"),
 "keefhaalik":  ("كيف حالك؟", "keef haalik?", "How are you?", "你好吗？"),
 "ween":        ("وين؟", "ween", "Where?", "哪里"),
 "mata":        ("متى؟", "mata", "When?", "什么时候"),
 "indimawid":   ("عندي موعد", "indi maw'id", "I have an appointment", "我有个约"),
 "tfaddal":     ("تفضل", "tfaddal", "Please / after you", "请"),
 "gahwa":       ("قهوة", "gahwa", "Coffee", "咖啡"),
 "shaahi":      ("شاهي", "shaahi", "Tea", "茶"),
 "gahwalaw":    ("قهوة لو سمحت", "gahwa, law samaht", "Coffee, please", "咖啡，麻烦你"),
 "hayyak":      ("حياك الله", "hayyaak allah", "Welcome — God greet you", "欢迎"),
 "yalla":       ("يلا", "yalla", "Let's go", "走吧"),
 "bard":        ("برد", "bard", "Cold", "冷"),
 "taabaan":     ("تعبان", "ta'baan", "Tired", "累了"),
 "marrahilu":   ("مرة حلو", "marra hilu", "Really lovely", "非常好"),
 "fiamaanillah": ("في امان الله", "fi amaan illah", "Goodbye — in God's keeping", "再见（愿真主保佑）"),
 "mashallah":   ("ما شاء الله", "maa shaa' allah", "How wonderful", "真好啊"),
}
NEW = {
 # 1
 "marhaba":     ("مرحبا", "marhaba", "Hello", "你好"),
 "sadeegi":     ("يا صديقي", "ya sadeegi", "My friend", "我的朋友"),
 "akhbaarik":   ("وش اخبارك؟", "wesh akhbaarik?", "What's your news?", "最近怎么样？"),
 "wint":        ("وانت؟", "w-int?", "And you?", "你呢？"),
 # 2
 "ynaasibik":   ("يناسبك؟", "ynaasibik?", "Does that suit you?", "你方便吗？"),
 "alahad":      ("يوم الاحد", "yoom al-ahad", "Sunday", "星期天"),
 "saaaarba":    ("الساعة اربع", "as-saa'a arba'", "Four o'clock", "四点钟"),
 "alasr":       ("العصر", "al-'asr", "In the afternoon", "下午"),
 "filmaktab":   ("في المكتب", "fil-maktab", "At the office", "在办公室"),
 # 3
 "ahlan":       ("اهلا وسهلا", "ahlan wa sahlan", "Welcome", "欢迎"),
 "ahlanbik":    ("اهلا بك", "ahlan bik", "Welcome to you too — the reply", "也欢迎你（回应）"),
 "gahwawalla":  ("قهوة ولا شاهي؟", "gahwa walla shaahi?", "Coffee or tea?", "咖啡还是茶？"),
 # 4
 "mabrook":     ("مبروك", "mabrook", "Congratulations", "恭喜"),
 "ybaarik":     ("الله يبارك فيك", "allah ybaarik feek", "God bless you — the reply", "愿真主赐福你（回应）"),
 "najaah":      ("نجاح", "najaah", "Success", "成功"),
 "mumtaaz":     ("ممتاز", "mumtaaz", "Excellent", "太棒了"),
 "fakhoor":     ("انا فخور", "ana fakhoor", "I'm proud", "我很骄傲"),
 "attullaab":   ("الطلاب", "at-tullaab", "The students", "学生们"),
 # 5
 "hadiyya":     ("هدية", "hadiyya", "A gift", "礼物"),
 "hadiyyalik":  ("هذي هدية لك", "hathi hadiyya lik", "This is a gift for you", "这是给你的礼物"),
 "shukranhadiyya": ("شكرا على الهدية", "shukran 'ala l-hadiyya", "Thank you for the gift", "谢谢你的礼物"),
 "anasaeed":    ("انا سعيد", "ana sa'eed", "I'm happy", "我很高兴"),
 # 6
 "asseen":      ("الصين", "as-seen", "China", "中国"),
 "soor":        ("سور الصين", "soor as-seen", "The Great Wall of China", "长城"),
 "soora":       ("صورة", "soora", "A photo", "照片"),
 "anamaak":     ("انا معك", "ana ma'aak", "I'm with you", "我和你在一起 / 我支持你"),
 # 7  the words he uses most in his talks
 "tayyib":      ("طيب", "tayyib", "OK / right, then", "好 / 那么"),
 "alaaga":      ("علاقة", "'alaaga", "A relationship", "关系"),
 "annaas":      ("الناس", "an-naas", "People", "人们"),
 "alhayaah":    ("الحياة", "al-hayaah", "Life", "生活"),
 "aththiga":    ("الثقة", "ath-thiga", "Trust", "信任"),
 "muallim":     ("معلم", "mu'allim", "A teacher", "老师"),
 "hayaahalaagaat": ("الحياة علاقات", "al-hayaah 'alaagaat", "Life is relationships", "生活就是关系"),
 # 8
 "azoor":       ("ابغى ازور الصين", "abgha azoor as-seen", "I want to visit China", "我想去中国看看"),
 "taaal":       ("تعال", "ta'aal", "Come!", "来吧"),
 "biithnillah": ("باذن الله", "bi-ithn illah", "God permitting", "若真主允许"),
 "bittawfeeg":  ("بالتوفيق", "bit-tawfeeg", "Good luck", "祝你顺利"),
 "ashoofik":    ("اشوفك في الرياض", "ashoofik fir-riyaadh", "See you in Riyadh", "利雅得见"),
}
EAR = {}
LEX = {}
LEX.update(KNOWN); LEX.update(NEW)
