"""Phase 3 - build master_dataset.csv

IMPORTANT (honesty): this is an AUTHOR-WRITTEN SYNTHETIC SEED dataset (template + slot filling),
modelled on publicly described Bangladesh scam patterns. It is NOT real collected SMS data.
Metrics measured on it are NOT real-world accuracy. Replace/extend with verified real data
(see docs/dataset_documentation.md) before making real-world claims.

Each template has a campaign_id (category-lang-index). Splits are made BY CAMPAIGN so the test set
contains templates the model never saw (unseen-scam-variation test).
"""
import csv, random, hashlib, pathlib, itertools
random.seed(7)
OUT = pathlib.Path(__file__).parent / "data"; OUT.mkdir(exist_ok=True)

BRANDS = ["bKash", "Nagad", "Rocket", "Upay", "DBBL", "BRAC Bank", "City Bank"]
BRANDS_BN = ["বিকাশ", "নগদ", "রকেট", "উপায়", "ব্যাংক"]
DOM = ["{b}-secure-verify.xyz", "{b}-login.top", "{b}-bonus.click", "verify-{b}.live", "{b}.account-update.icu", "bit.ly/3xKq{n}", "tinyurl.com/{b}{n}"]
AMT = ["500", "2,000", "5,000", "10,000", "25,000", "50,000"]
NAMES = ["Rahim", "Karim", "Sumi", "Nasrin", "Tanvir", "Mitu"]

def fill(t):
    b = random.choice(BRANDS); bl = b.lower().replace(" ", "")
    return t.format(b=b, bn=random.choice(BRANDS_BN), dom=random.choice(DOM).format(b=bl, n=random.randint(10, 99)),
                    amt=random.choice(AMT), name=random.choice(NAMES), ph="01" + random.choice("3456789") + str(random.randint(10**7, 10**8 - 1)),
                    n=random.randint(1000, 9999), h=random.choice([1, 2, 3, 6, 12, 24]), tx=random.choice("ABCDEFGH") + str(random.randint(10**8, 10**9 - 1)))

# (fraud_status, category, lang) -> templates
T = {}
def add(cat, lang, *ts): T[(cat, lang)] = list(ts)

# ---------------- OTP / PIN harvesting ----------------
add("otp_pin_harvesting", "en",
    "{b}: Your account has a pending security check. Reply with the OTP you just received to keep your account active.",
    "Dear customer, we sent a code to your phone by mistake. Please send me the 6 digit code now, it is urgent.",
    "{b} support: to cancel the wrong transaction of Tk {amt}, share your PIN with our agent immediately.",
    "Congrats! To receive your refund we need your {b} PIN and the verification code. Reply within {h} hours.")
add("otp_pin_harvesting", "bn",
    "প্রিয় গ্রাহক, আপনার {bn} অ্যাকাউন্টে নিরাপত্তা যাচাই বাকি। এখনই আপনার ফোনে আসা ওটিপি কোডটি আমাদের জানান।",
    "ভুলবশত আপনার নম্বরে একটি কোড চলে গেছে। দয়া করে কোডটি ফেরত পাঠান, খুবই জরুরি।",
    "{bn} থেকে বলছি, ভুল লেনদেন {amt} টাকা বাতিল করতে এখনই আপনার পিন নম্বর দিন।",
    "আপনার রিফান্ড পেতে {bn} পিন ও ভেরিফিকেশন কোড {h} ঘণ্টার মধ্যে পাঠিয়ে দিন।")
add("otp_pin_harvesting", "banglish",
    "{b} theke bolchi, apnar account e security check baki. ekhoni apnar phone e asha OTP code ta amake din.",
    "bhul kore apnar number e ekta code chole geche. code ta ferot pathan please, khub joruri.",
    "{b} support: vul transaction Tk {amt} cancel korte ekhoni apnar PIN number ta den.",
    "refund pete hole {b} PIN ar verification code {h} ghontar moddhe pathiye din.")

# ---------------- Phishing (link) ----------------
add("phishing", "en",
    "{b} Alert: your account will be suspended today. Verify immediately at http://{dom} to avoid permanent block.",
    "Security notice: unusual login detected on your {b} account. Confirm your identity here: https://{dom}",
    "Your {b} KYC has expired. Update now at {dom} or your wallet will be locked in {h} hours.",
    "Dear user, a payment of Tk {amt} is on hold. Login at http://{dom} to release it.")
add("phishing", "bn",
    "{bn} সতর্কতা: আপনার অ্যাকাউন্ট আজই বন্ধ হয়ে যাবে। এখনই http://{dom} লিংকে গিয়ে যাচাই করুন।",
    "নিরাপত্তা বিজ্ঞপ্তি: আপনার {bn} অ্যাকাউন্টে সন্দেহজনক লগইন হয়েছে। পরিচয় নিশ্চিত করতে ক্লিক করুন: https://{dom}",
    "আপনার {bn} কেওয়াইসি মেয়াদোত্তীর্ণ। {h} ঘণ্টার মধ্যে {dom} এ আপডেট না করলে ওয়ালেট লক হবে।",
    "{amt} টাকার পেমেন্ট আটকে আছে। ছাড়াতে http://{dom} এ লগইন করুন।")
add("phishing", "banglish",
    "{b} alert: apnar account ajkei bondho hoye jabe. ekhoni http://{dom} e giye verify korun.",
    "security notice: apnar {b} account e suspicious login hoyeche. identity confirm korte click korun: https://{dom}",
    "apnar {b} KYC expire hoye geche. {h} ghontar moddhe {dom} e update na korle wallet lock hobe.",
    "Tk {amt} payment atke ache. chharate http://{dom} e login korun.")

# ---------------- Financial scam / prize ----------------
add("financial_scam", "en",
    "Congratulations {name}! You have won Tk {amt} in the {b} lucky draw. Send Tk 500 processing fee to claim your prize.",
    "You are selected for a cashback reward of Tk {amt}. Pay the customs fee first and we will release the money today.",
    "Your lottery prize is ready. To receive it, send a registration fee to {ph} and do not tell anyone.",
    "Free gift card for you! Click http://{dom} and pay a small delivery fee to claim.")
add("financial_scam", "bn",
    "অভিনন্দন {name}! {bn} লাকি ড্রতে আপনি {amt} টাকা জিতেছেন। পুরস্কার পেতে ৫০০ টাকা প্রসেসিং ফি পাঠান।",
    "আপনি {amt} টাকার ক্যাশব্যাক পুরস্কারের জন্য নির্বাচিত। আগে কাস্টমস ফি দিন, আজই টাকা ছাড় হবে।",
    "আপনার লটারির পুরস্কার প্রস্তুত। পেতে {ph} নম্বরে রেজিস্ট্রেশন ফি পাঠান এবং কাউকে বলবেন না।",
    "আপনার জন্য ফ্রি গিফট কার্ড! http://{dom} এ গিয়ে সামান্য ডেলিভারি ফি দিয়ে নিন।")
add("financial_scam", "banglish",
    "congratulations {name}! {b} lucky draw te apni Tk {amt} jitechen. puroskar pete 500 taka processing fee pathan.",
    "apni Tk {amt} cashback reward er jonno select hoyechen. age customs fee din, ajkei taka chharbo.",
    "apnar lottery puroskar ready. pete hole {ph} e registration fee pathan ar kauke bolben na.",
    "apnar jonno free gift card! http://{dom} e giye ektu delivery fee diye nin.")

# ---------------- Impersonation ----------------
add("impersonation", "en",
    "This is {b} head office. Your son is in trouble, send Tk {amt} to {ph} now and keep this confidential.",
    "Hi, it's me, I lost my phone and I am using a new number. Please send Tk {amt} to {ph} bKash right away, I will pay back tonight.",
    "I am calling from the Bangladesh Police cyber unit. A case has been filed against your number. Pay Tk {amt} to {ph} to close it.",
    "{b} manager here. We found a problem in your account; transfer your balance to the safe account {ph} immediately.")
add("impersonation", "bn",
    "আমি {bn} হেড অফিস থেকে বলছি। আপনার ছেলে বিপদে, এখনই {ph} নম্বরে {amt} টাকা পাঠান এবং কাউকে জানাবেন না।",
    "আমি, ফোন হারিয়ে ফেলেছি, নতুন নম্বর থেকে লিখছি। এখনই {ph} নম্বরে {amt} টাকা বিকাশ করো, রাতে ফেরত দেব।",
    "আমি পুলিশের সাইবার ইউনিট থেকে বলছি। আপনার নম্বরে মামলা হয়েছে। বন্ধ করতে {ph} এ {amt} টাকা দিন।",
    "{bn} ম্যানেজার বলছি। আপনার অ্যাকাউন্টে সমস্যা, এখনই সব টাকা নিরাপদ অ্যাকাউন্ট {ph} এ ট্রান্সফার করুন।")
add("impersonation", "banglish",
    "ami {b} head office theke bolchi. apnar chele bipode, ekhoni {ph} e Tk {amt} pathan ar kauke janaben na.",
    "ami bolchi, phone hariye felechi, notun number theke likhchi. ekhoni {ph} e Tk {amt} bkash koro, raate ferot dibo.",
    "ami police er cyber unit theke bolchi. apnar number e case hoyeche. bondho korte {ph} e Tk {amt} din.",
    "{b} manager bolchi. apnar account e somossha, ekhoni sob taka safe account {ph} e transfer korun.")

# ---------------- Fake job ----------------
add("job_scam", "en",
    "Hiring now! Work from home, earn Tk {amt} daily. No experience needed. Pay a registration fee of Tk 1,000 to confirm your seat.",
    "You are shortlisted for an overseas job in Dubai. Send Tk {amt} advance for visa processing to {ph}.",
    "Part-time job: like and share videos and get paid. Join our Telegram and deposit a Tk 500 security fee first.",
    "Your CV was selected by a multinational company. Pay the training fee today to receive the appointment letter.")
add("job_scam", "bn",
    "জরুরি নিয়োগ! ঘরে বসে কাজ করে দৈনিক {amt} টাকা আয় করুন। অভিজ্ঞতা লাগবে না। সিট নিশ্চিত করতে ১,০০০ টাকা রেজিস্ট্রেশন ফি দিন।",
    "আপনি দুবাইয়ের চাকরির জন্য নির্বাচিত। ভিসা প্রসেসিংয়ের জন্য {ph} নম্বরে {amt} টাকা অগ্রিম পাঠান।",
    "পার্টটাইম কাজ: ভিডিও লাইক-শেয়ার করে টাকা আয় করুন। আগে টেলিগ্রামে যুক্ত হয়ে ৫০০ টাকা সিকিউরিটি ফি জমা দিন।",
    "আপনার সিভি একটি বহুজাতিক কোম্পানি বাছাই করেছে। নিয়োগপত্র পেতে আজই ট্রেনিং ফি জমা দিন।")
add("job_scam", "banglish",
    "hiring now! ghore boshe kaj kore daily Tk {amt} income korun. experience lagbe na. seat confirm korte 1000 taka registration fee din.",
    "apni Dubai job er jonno shortlist hoyechen. visa processing er jonno {ph} e Tk {amt} advance pathan.",
    "part time job: video like share kore taka income korun. age telegram e join hoye 500 taka security fee joma din.",
    "apnar CV ekta multinational company select korechhe. appointment letter pete ajkei training fee din.")

# ---------------- Investment ----------------
add("investment_scam", "en",
    "Invest Tk {amt} today and get guaranteed 30% profit daily. Risk free! Limited seats, join now at {dom}.",
    "Double your money in 7 days with our crypto trading group. Deposit to {ph} and watch your balance grow.",
    "Our AI trading bot gives 200% returns. Early members already withdrew lakhs. Send the first deposit to start.",
    "Exclusive forex signal group: guaranteed profit, send Tk {amt} to the manager's {b} number to unlock.")
add("investment_scam", "bn",
    "আজ {amt} টাকা বিনিয়োগ করুন এবং দৈনিক ৩০% নিশ্চিত লাভ পান। ঝুঁকিমুক্ত! সীমিত সিট, এখনই {dom} এ যোগ দিন।",
    "৭ দিনে টাকা দ্বিগুণ করুন আমাদের ক্রিপ্টো গ্রুপে। {ph} নম্বরে জমা দিন এবং ব্যালেন্স বাড়তে দেখুন।",
    "আমাদের এআই ট্রেডিং বট ২০০% রিটার্ন দেয়। আগের সদস্যরা লাখ টাকা তুলেছে। শুরু করতে প্রথম ডিপোজিট পাঠান।",
    "এক্সক্লুসিভ ফরেক্স সিগন্যাল গ্রুপ: নিশ্চিত লাভ, আনলক করতে ম্যানেজারের {bn} নম্বরে {amt} টাকা পাঠান।")
add("investment_scam", "banglish",
    "ajke Tk {amt} invest korun ar daily 30% nishchit labh pan. jhunki-mukto! limited seat, ekhoni {dom} e join korun.",
    "7 din e taka dwigun korun amader crypto group e. {ph} e deposit din ar balance barte dekhun.",
    "amader AI trading bot 200% return dey. ager member ra lakh taka tulechhe. shuru korte first deposit pathan.",
    "exclusive forex signal group: nishchit labh, unlock korte manager er {b} number e Tk {amt} pathan.")

# ---------------- E-commerce scam ----------------
add("ecommerce_scam", "en",
    "Flash sale! iPhone 15 only Tk {amt}. Order now, pay in advance via {b} to {ph}. Only 3 left!",
    "Your parcel is held at customs. Pay a Tk {amt} release fee at http://{dom} or it will be returned.",
    "Daraz mega offer: 90% off, click {dom} and pay the full amount first to confirm your order.",
    "Delivery failed. Re-schedule and pay the Tk 50 redelivery charge at http://{dom} within {h} hours.")
add("ecommerce_scam", "bn",
    "ফ্ল্যাশ সেল! আইফোন ১৫ মাত্র {amt} টাকা। এখনই অর্ডার করুন, {ph} নম্বরে আগে {bn} করুন। মাত্র ৩টি বাকি!",
    "আপনার পার্সেল কাস্টমসে আটকে আছে। {amt} টাকা ছাড় ফি http://{dom} এ দিন, নইলে ফেরত যাবে।",
    "দারাজ মেগা অফার: ৯০% ছাড়, {dom} এ ক্লিক করে পুরো টাকা আগে দিয়ে অর্ডার নিশ্চিত করুন।",
    "ডেলিভারি ব্যর্থ। {h} ঘণ্টার মধ্যে http://{dom} এ ৫০ টাকা রিডেলিভারি চার্জ দিয়ে সময় ঠিক করুন।")
add("ecommerce_scam", "banglish",
    "flash sale! iPhone 15 matro Tk {amt}. ekhoni order korun, {ph} e age {b} korun. matro 3 ta baki!",
    "apnar parcel customs e atke ache. Tk {amt} chhar fee http://{dom} e din, noyto ferot jabe.",
    "daraz mega offer: 90% chhar, {dom} e click kore puro taka age diye order confirm korun.",
    "delivery fail. {h} ghontar moddhe http://{dom} e 50 taka redelivery charge diye time thik korun.")

# ---------------- Legitimate (incl. hard negatives) ----------------
add("legitimate_txn", "en",
    "{b}: You have received Tk {amt} from {ph}. Fee Tk 0.00. TrxID {tx}. Thank you.",
    "{b}: Cash Out Tk {amt} successful to agent {ph}. Fee Tk 18.50. Balance Tk 1,240.00. TrxID {tx}.",
    "{b}: Payment of Tk {amt} to merchant completed. TrxID {tx}. Thank you for using {b}.",
    "Your {b} account was credited with Tk {amt}. Available balance Tk 8,450.00. TrxID {tx}.")
add("legitimate_txn", "bn",
    "{bn}: আপনি {ph} থেকে {amt} টাকা পেয়েছেন। ফি ০.০০ টাকা। ট্রানজেকশন আইডি {tx}। ধন্যবাদ।",
    "{bn}: এজেন্ট {ph} এ {amt} টাকা ক্যাশ আউট সফল। ফি ১৮.৫০ টাকা। ব্যালেন্স ১,২৪০ টাকা। ট্রানজেকশন {tx}।",
    "{bn}: মার্চেন্টকে {amt} টাকা পেমেন্ট সম্পন্ন। ট্রানজেকশন {tx}। {bn} ব্যবহারের জন্য ধন্যবাদ।",
    "আপনার {bn} অ্যাকাউন্টে {amt} টাকা জমা হয়েছে। বর্তমান ব্যালেন্স ৮,৪৫০ টাকা। ট্রানজেকশন {tx}।")
add("legitimate_txn", "banglish",
    "{b}: apni {ph} theke Tk {amt} peyechen. Fee Tk 0.00. TrxID {tx}. dhonnobad.",
    "{b}: agent {ph} e Tk {amt} cash out successful. Fee Tk 18.50. Balance Tk 1,240. TrxID {tx}.",
    "{b}: merchant ke Tk {amt} payment complete. TrxID {tx}. {b} byabohar korar jonno dhonnobad.",
    "apnar {b} account e Tk {amt} joma hoyeche. current balance Tk 8,450. TrxID {tx}.")

add("legitimate_awareness", "en",
    "{b} reminder: we will never ask for your PIN or OTP. Never share them with anyone, even our staff.",
    "Your OTP is {n}. Do not share this code with anyone. {b} will never call to ask for it. Valid for 5 minutes.",
    "Beware of fraud: do not click unknown links claiming to be from {b}. Report suspicious messages to our official helpline.",
    "Security tip: always check the official app for offers. {b} never asks for your password by SMS.")
add("legitimate_awareness", "bn",
    "{bn} সতর্কতা: আমরা কখনো আপনার পিন বা ওটিপি চাই না। কারো সাথে, এমনকি আমাদের কর্মীর সাথেও শেয়ার করবেন না।",
    "আপনার ওটিপি {n}। এই কোড কাউকে দেবেন না। {bn} কখনো ফোন করে এটি চাইবে না। মেয়াদ ৫ মিনিট।",
    "প্রতারণা থেকে সাবধান: {bn} পরিচয় দিয়ে আসা অচেনা লিংকে ক্লিক করবেন না। সন্দেহজনক মেসেজ আমাদের অফিসিয়াল হেল্পলাইনে জানান।",
    "নিরাপত্তা পরামর্শ: অফার জানতে সবসময় অফিসিয়াল অ্যাপ দেখুন। {bn} কখনো এসএমএসে পাসওয়ার্ড চায় না।")
add("legitimate_awareness", "banglish",
    "{b} reminder: amra kokhono apnar PIN ba OTP chai na. kauke share korben na, amader staff ke-o na.",
    "apnar OTP {n}. ei code kauke diben na. {b} kokhono phone kore eta chaibe na. 5 minute valid.",
    "protarona theke sabdhan: {b} er naam e asha ochena link e click korben na. sondehojonok message amader official helpline e janan.",
    "security tip: offer jante sobsomoy official app dekhun. {b} kokhono SMS e password chay na.")

add("legitimate_general", "en",
    "Hi, are we still meeting at 6 pm today? Please confirm, I'll bring the documents.",
    "Your electricity bill of Tk {amt} for this month is due on the 25th. Pay via the official app or any branch.",
    "Reminder: your appointment with Dr. {name} is tomorrow at 10:30 AM. Reply C to confirm.",
    "Your Foodpanda order has been picked up and will arrive in about 20 minutes.")
add("legitimate_general", "bn",
    "হ্যালো, আজ সন্ধ্যা ৬টায় কি আমরা দেখা করছি? নিশ্চিত করো, আমি কাগজপত্র নিয়ে আসব।",
    "এই মাসের {amt} টাকার বিদ্যুৎ বিল ২৫ তারিখের মধ্যে পরিশোধ করুন। অফিসিয়াল অ্যাপ বা যেকোনো শাখায় দেওয়া যাবে।",
    "অনুস্মারক: ডা. {name} এর সাথে আপনার অ্যাপয়েন্টমেন্ট আগামীকাল সকাল ১০:৩০টায়। নিশ্চিত করতে C লিখে উত্তর দিন।",
    "আপনার ফুডপান্ডা অর্ডারটি পিকআপ হয়েছে, প্রায় ২০ মিনিটে পৌঁছে যাবে।")
add("legitimate_general", "banglish",
    "hi, ajke bikel 6 tay ki amra dekha korchi? confirm koro, ami documents niye ashbo.",
    "ei mashe apnar Tk {amt} electricity bill 25 tarikher moddhe dite hobe. official app ba je kono branch e dewa jabe.",
    "reminder: Dr. {name} er sathe apnar appointment agamikal sokal 10:30 e. confirm korte C likhe reply din.",
    "apnar Foodpanda order pickup hoyeche, prai 20 minute e pouchhe jabe.")


# ---------------- more legitimate coverage (added after first evaluation showed high false-positive rate) ----------------
def ext(cat, lang, *ts): T[(cat, lang)].extend(ts)
ext("legitimate_txn", "en",
    "{b}: Send Money Tk {amt} to {ph} successful. Fee Tk 5.00. Balance Tk 3,120.00. TrxID {tx}.",
    "{b}: Mobile Recharge Tk 100 for {ph} successful. TrxID {tx}.",
    "{b}: Bill payment Tk {amt} to DESCO completed. TrxID {tx}. Keep this SMS as your receipt.",
    "{b}: Add Money Tk {amt} from your bank account successful. TrxID {tx}. New balance Tk 5,300.00.")
ext("legitimate_txn", "bn",
    "{bn}: {ph} নম্বরে {amt} টাকা সেন্ড মানি সফল। ফি ৫ টাকা। ব্যালেন্স ৩,১২০ টাকা। ট্রানজেকশন {tx}।",
    "{bn}: {ph} নম্বরে ১০০ টাকা মোবাইল রিচার্জ সফল। ট্রানজেকশন {tx}।",
    "{bn}: ডেসকো বিল {amt} টাকা পরিশোধ সম্পন্ন। ট্রানজেকশন {tx}। রসিদ হিসেবে এই এসএমএস রাখুন।",
    "{bn}: ব্যাংক থেকে {amt} টাকা অ্যাড মানি সফল। ট্রানজেকশন {tx}। নতুন ব্যালেন্স ৫,৩০০ টাকা।")
ext("legitimate_txn", "banglish",
    "{b}: {ph} e Tk {amt} send money successful. Fee Tk 5.00. Balance Tk 3,120. TrxID {tx}.",
    "{b}: {ph} e Tk 100 mobile recharge successful. TrxID {tx}.",
    "{b}: DESCO bill Tk {amt} payment complete. TrxID {tx}. receipt hishebe ei SMS rakhun.",
    "{b}: bank theke Tk {amt} add money successful. TrxID {tx}. notun balance Tk 5,300.")
ext("legitimate_awareness", "en",
    "Dear customer, your {b} app login code is {n}. If you did not request it, ignore this message and never share the code.",
    "Official notice from {b}: fraudsters pretend to be our agents. We do not call to ask for PIN. Call 16247 only from the official app.",
    "Do not give your OTP to anyone claiming to be from the bank. If you receive such a call, hang up and visit your nearest branch.",
    "News: police warn about fake job offers asking for registration fees. Never pay in advance for a job.")
ext("legitimate_awareness", "bn",
    "প্রিয় গ্রাহক, আপনার {bn} অ্যাপ লগইন কোড {n}। আপনি না চেয়ে থাকলে মেসেজটি উপেক্ষা করুন এবং কোড কাউকে দেবেন না।",
    "{bn} এর অফিসিয়াল বিজ্ঞপ্তি: প্রতারকরা আমাদের এজেন্ট সেজে ফোন করে। আমরা পিন চাই না। শুধু অফিসিয়াল অ্যাপ থেকেই যোগাযোগ করুন।",
    "ব্যাংক থেকে বলছি দাবি করে কেউ ওটিপি চাইলে দেবেন না। এমন ফোন এলে কেটে দিয়ে নিকটস্থ শাখায় যান।",
    "সংবাদ: নিয়োগের নামে রেজিস্ট্রেশন ফি চাওয়া ভুয়া অফার নিয়ে পুলিশের সতর্কতা। চাকরির জন্য আগে টাকা দেবেন না।")
ext("legitimate_awareness", "banglish",
    "dear customer, apnar {b} app login code {n}. apni na chaile ei message ignore korun ar code kauke diben na.",
    "{b} er official notice: protarok ra amader agent shaje phone kore. amra PIN chai na. shudhu official app theke jogajog korun.",
    "bank theke bolchi bole keu OTP chaile diben na. emon phone ale kete diye kachher branch e jan.",
    "news: job er naam e registration fee chaoya vua offer niye police er sotorkota. job er jonno age taka diben na.")
ext("legitimate_general", "en",
    "Your Grameenphone 5GB data pack (Tk {amt}) is active for 7 days. Dial *121*1# to check balance.",
    "Your parcel from Pathao has been delivered. Rate your delivery experience in the app.",
    "Exam result published. Check your result on the official board website.",
    "Class tomorrow is rescheduled to 11 am. Please bring your lab reports.")
ext("legitimate_general", "bn",
    "আপনার গ্রামীণফোন ৫জিবি ডাটা প্যাক ({amt} টাকা) ৭ দিনের জন্য চালু হয়েছে। ব্যালেন্স জানতে *১২১*১# ডায়াল করুন।",
    "পাঠাও থেকে আপনার পার্সেল ডেলিভারি সম্পন্ন হয়েছে। অ্যাপে ডেলিভারি রেটিং দিন।",
    "পরীক্ষার ফল প্রকাশিত হয়েছে। অফিসিয়াল বোর্ড ওয়েবসাইটে ফল দেখুন।",
    "আগামীকালের ক্লাস সকাল ১১টায় হবে। ল্যাব রিপোর্ট সাথে আনবেন।")
ext("legitimate_general", "banglish",
    "apnar Grameenphone 5GB data pack (Tk {amt}) 7 diner jonno active. balance jante *121*1# dial korun.",
    "Pathao theke apnar parcel deliver hoyeche. app e delivery rating din.",
    "exam result publish hoyeche. official board website e result dekhun.",
    "agamikal er class sokal 11 tay hobe. lab report sathe anben.")
add("legitimate_service", "en",
    "{b}: Your monthly statement is ready in the app. No action is required.",
    "Your bank card ending 4821 was used for Tk {amt} at a supermarket. If this was not you, call the number on the back of your card.",
    "Dear customer, our branch will remain closed on Friday for the public holiday. Online services stay available.",
    "Your loan instalment of Tk {amt} is due on the 5th. Please maintain balance in your account.",
    "Thank you for visiting our branch. Your complaint has been registered, reference no {tx}.",
    "Your new debit card has been dispatched and will arrive in 5 working days. Activate it from the official app.",
    "{b}: password changed successfully. If this was you, no action needed.",
    "Welcome to {b}! Your account is now open. Visit any branch with your NID to collect your cheque book.")
add("legitimate_service", "bn",
    "{bn}: আপনার মাসিক স্টেটমেন্ট অ্যাপে প্রস্তুত। কোনো পদক্ষেপ লাগবে না।",
    "৪৮২১ শেষ হওয়া আপনার কার্ডে সুপারশপে {amt} টাকা খরচ হয়েছে। আপনি না করলে কার্ডের পেছনের নম্বরে কল করুন।",
    "প্রিয় গ্রাহক, সরকারি ছুটির কারণে শুক্রবার আমাদের শাখা বন্ধ থাকবে। অনলাইন সেবা চালু থাকবে।",
    "আপনার {amt} টাকার ঋণের কিস্তি ৫ তারিখে প্রযোজ্য। অ্যাকাউন্টে পর্যাপ্ত ব্যালেন্স রাখুন।",
    "আমাদের শাখায় আসার জন্য ধন্যবাদ। আপনার অভিযোগ নথিভুক্ত হয়েছে, রেফারেন্স নম্বর {tx}।",
    "আপনার নতুন ডেবিট কার্ড পাঠানো হয়েছে, ৫ কার্যদিবসে পৌঁছাবে। অফিসিয়াল অ্যাপ থেকে চালু করুন।",
    "{bn}: পাসওয়ার্ড সফলভাবে পরিবর্তন হয়েছে। আপনি করে থাকলে কিছু করতে হবে না।",
    "{bn}-এ স্বাগতম! আপনার অ্যাকাউন্ট খোলা হয়েছে। চেকবই নিতে এনআইডি নিয়ে যেকোনো শাখায় আসুন।")
add("legitimate_service", "banglish",
    "{b}: apnar monthly statement app e ready. kono action lagbe na.",
    "4821 shesh howa apnar card e supershop e Tk {amt} khoroch hoyeche. apni na korle card er pechoner number e call korun.",
    "dear customer, sarkari chhutir karone shukrobar amader branch bondho thakbe. online service chalu thakbe.",
    "apnar Tk {amt} loan kistir date 5 tarikh. account e porjapto balance rakhun.",
    "amader branch e ashar jonno dhonnobad. apnar complaint register hoyeche, reference no {tx}.",
    "apnar notun debit card pathano hoyeche, 5 working day te pouchabe. official app theke activate korun.",
    "{b}: password successfully change hoyeche. apni korle kichu korte hobe na.",
    "{b} e shagotom! apnar account khola hoyeche. chequebook nite NID niye je kono branch e ashun.")

LEGIT = {"legitimate_txn", "legitimate_awareness", "legitimate_general", "legitimate_service"}
rows = []
for (cat, lang), tpls in T.items():
    for ti, t in enumerate(tpls):
        n = len(tpls); split = "test" if ti >= n - (2 if n >= 8 else 1) else "val" if ti >= n - (4 if n >= 8 else 2) else "train"   # campaign-level split: whole template held out
        seen = set()
        for _ in range(80):
            s = fill(t)
            if s in seen: continue
            seen.add(s)
            if len(seen) >= (10 if cat in LEGIT else 14): break
        for s in seen:
            legit = cat in LEGIT
            rows.append(dict(
                sample_id="S" + hashlib.sha1(s.encode()).hexdigest()[:10], message_text=s, language=lang,
                fraud_status="legitimate" if legit else "fraud", fraud_category=cat, source="synthetic_template_v1",
                source_reference="ml/build_dataset.py", verification_status="author_labelled_synthetic",
                campaign_id=f"{cat}-{lang}-{ti}", collection_date="2026-12-15", privacy_status="no_real_pii", split=split))

# remove exact duplicates
seen, out = set(), []
for r in rows:
    k = r["message_text"].lower()
    if k in seen: continue
    seen.add(k); out.append(r)
random.shuffle(out)
with open(OUT / "master_dataset.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
from collections import Counter
print(len(out), "rows"); print(Counter(r["split"] for r in out)); print(Counter(r["language"] for r in out)); print(Counter(r["fraud_status"] for r in out))
