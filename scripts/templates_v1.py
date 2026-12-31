"""Extra templates, languages, names and addresses added in v1. Used by generate.py.

Template syntax is the same as in generate.py. The Indian-language lines were written by an AI assistant and have
been checked by a second AI, not by native speakers.
"""

CLEAN_EN = [
    ("Patient {=name} was admitted today. Emergency contact: {IN_PHONE}.", "en", "report"),
    ("School admission form\nParent: {=name}\nAadhaar: {AADHAAR}\nPhone: {IN_PHONE}", "en", "form"),
    ("Gas connection request. Consumer {=name}, Aadhaar {AADHAAR}, bank account {BANK_ACCOUNT}.", "en", "form"),
    ("Hi, I changed my number. New one is {IN_PHONE}, old one stops working on Monday.", "en", "chat"),
    ("For the visa file: passport {PASSPORT}, email {EMAIL}, phone {IN_PHONE}.", "en", "email"),
    ("Tenant verification: {=name}, voter card {VOTER_ID}, driving licence {DRIVING_LICENCE}.", "en", "form"),
    ("FASTag for vehicle {VEHICLE_REG} is low on balance. Recharge from {UPI}.", "en", "sms"),
    ("We could not verify PAN {PAN}. Upload a clear photo and try again.", "en", "sms"),
    ("Freelancer invoice\nPayee: {=name}\nPAN: {PAN}\nUPI: {UPI}\nEmail: {EMAIL}", "en", "invoice"),
    ("Your card {CARD} is due for replacement. Reply YES to confirm.", "en", "sms"),
    ("GST registration {GSTIN} was approved. Login details are sent to {EMAIL}.", "en", "email"),
    ("Lost and found: a wallet with licence {DRIVING_LICENCE} and voter card {VOTER_ID}.", "en", "notice"),
    ("Hotel check-in: {=name}, ID proof Aadhaar {AADHAAR}, car {VEHICLE_REG}.", "en", "form"),
]

HINGLISH = [
    ("sir mera naam {=name} hai, aadhaar {AADHAAR}, SIM chalu nahi hua abhi tak", "hinglish", "chat"),
    ("papa ka pan {PAN} aur phone {IN_PHONE} dono update karne hai", "hinglish", "chat"),
    ("kiraya {UPI} pe daal diya, screenshot bhej raha hu", "hinglish", "chat"),
    ("bhaiya delivery ke liye {IN_PHONE} pe call karna, bell kharab hai", "hinglish", "chat"),
    ("mera card {CARD} block kar do jaldi, kho gaya hai", "hinglish", "chat"),
    ("{=first} ne bola account {BANK_ACCOUNT} mein bhejna, ifsc {IFSC}", "hinglish", "chat"),
    ("bike {VEHICLE_REG} ka insurance khatam ho gaya, renew karwa do", "hinglish", "chat"),
    ("resume {EMAIL} pe bhej dena, HR ka naam {=name} hai", "hinglish", "chat"),
    ("passport {PASSPORT} ka status kya hai, do hafte ho gaye", "hinglish", "chat"),
    ("dukaan ka gst {GSTIN} hai, bill isi pe banana", "hinglish", "chat"),
    ("voter card {VOTER_ID} mein naam galat hai, kaise theek hoga", "hinglish", "chat"),
    ("DL {DRIVING_LICENCE} expire ho gaya, online renew hota hai kya", "hinglish", "chat"),
    ("bank wale VID {VID} maang rahe, de du kya?", "hinglish", "chat"),
]

DEVA = [
    ("कृपया {IN_PHONE} पर संपर्क करें।", "hi", "notice"),
    ("आधार संख्या {AADHAAR} सत्यापित हो गई है।", "hi", "sms"),
    ("मेरा खाता {BANK_ACCOUNT} बंद कर दीजिए।", "hi", "chat"),
    ("कार्ड {CARD} खो गया है, ब्लॉक करें।", "hi", "chat"),
    ("नाम: {=name}\nआधार: {AADHAAR}", "hi", "form"),
    ("नाम: {=name}\nमोबाइल: {IN_PHONE}\nखाता: {BANK_ACCOUNT}", "hi", "form"),
    ("खाते क्रमांक {BANK_ACCOUNT} तपासा.", "mr", "notice"),
    ("वीआईडी {VID} से केवाईसी करें।", "hi", "sms"),
    ("mera aadhaar {AADHAAR} hai, check karo", "hinglish", "chat"),
    ("कृपया {IN_PHONE} या {IN_PHONE} पर फोन करें।", "hi", "notice"),
]

OCR = [
    ("Unique Identification Authority of India\nEnrolment slip\nAadhaar {AADHAAR}\n{=name}", "en", "ocr"),
    ("BANK PASSBOOK\nName {=name}\nAccount No {BANK_ACCOUNT}\nIFSC {IFSC}\nMobile {IN_PHONE}", "en", "ocr"),
    ("TAX INVOICE GSTIN {GSTIN} Place of supply {=city}", "en", "ocr"),
    ("CERTIFICATE OF REGISTRATION {VEHICLE_REG} Fuel PETROL Seating 5", "en", "ocr"),
    ("UNION OF INDIA DRIVING LICENCE {DRIVING_LICENCE} {=name}", "en", "ocr"),
    ("VISITING CARD {=name} Sales Manager M {IN_PHONE} E {EMAIL}", "en", "ocr"),
    ("Passport copy page 1 {PASSPORT} INDIAN Place of birth {=city}", "en", "ocr"),
    ("EPIC {VOTER_ID} Elector name {=name}", "en", "ocr"),
    ("PAN {PAN} Signature", "en", "ocr"),
    ("UPI QR stand {UPI} Scan and pay", "en", "ocr"),
    ("e-Aadhaar VID {VID} Download date 04/02/2026", "en", "ocr"),
    ("POS slip card {CARD} APPROVED", "en", "ocr"),
]

SPLIT = [
    ("mera aadhaar {AADHAAR} hai", "hinglish", "chat"),
    ("My Aadhaar is {AADHAAR}, please update the record.", "en", "chat"),
    ("WhatsApp: {IN_PHONE}", "en", "chat"),
    ("Permanent Account Number {PAN} of {=name}", "en", "form"),
    ("Bill to GSTIN {GSTIN}, net 30 days.", "en", "invoice"),
    ("Send it to a/c {BANK_ACCOUNT}", "en", "chat"),
    ("Branch code {IFSC}", "en", "form"),
    ("card no {CARD} se payment hua", "hinglish", "chat"),
    ("Aadhaar virtual ID is {VID}", "en", "form"),
    ("write to {EMAIL} for the form", "en", "notice"),
    ("Travel document {PASSPORT}, {=name}", "en", "form"),
    ("Voter card {VOTER_ID}", "en", "form"),
    ("licence {DRIVING_LICENCE} ka photo bhejo", "hinglish", "chat"),
    ("Cab {VEHICLE_REG} is waiting outside", "en", "sms"),
    ("pay {UPI} today", "en", "chat"),
]

CHECKSUM_FAIL = [
    ("Your service request {~AADHAAR_BAD} is closed.", "en", "sms"),
    ("Parcel ID {~CARD_BAD} reached the {=city} hub.", "en", "sms"),
    ("Asset tag {~VID_BAD}, laptop, 16 GB", "en", "label"),
    ("Certificate no. {~AADHAAR_BAD} issued on {~DATE}", "en", "form"),
    ("Gift voucher {~CARD_BAD} worth {~AMOUNT}, valid till {~DATE}.", "en", "sms"),
    ("Internal code {~GSTIN_BAD}, do not share outside the team", "en", "email"),
    ("booking id {~AADHAAR_BAD} hai, counter pe dikha dena", "hinglish", "chat"),
    ("Barcode {~VID_BAD} scanned at gate 3", "en", "label"),
    ("Exam roll number {~AADHAAR_BAD}, centre {=city}", "en", "form"),
    ("coupon {~CARD_BAD} laga do, discount milega", "hinglish", "chat"),
]

NEAR_MISS = [
    ("Bill no {~INVOICE_PHONELIKE}, table 12, {~AMOUNT}", "en", "invoice"),
    ("train ka PNR {~PNR} hai, waiting clear ho gaya", "hinglish", "chat"),
    ("Courier AWB {~AWB} is out for delivery in {=city}.", "en", "sms"),
    ("Refund ref {~TXN_REF} was raised on {~DATE}.", "en", "sms"),
    ("part number {~SKU_IFSCLIKE} out of stock hai", "hinglish", "chat"),
    ("Employee {~EMPLOYEE_ID} joined on {~DATE}.", "en", "report"),
    ("helpline {~TOLLFREE} pe call karo", "hinglish", "chat"),
    ("Build {~VERSION} failed, last good commit {~COMMIT}", "en", "chat"),
    ("Office landline {~PHONE_SHORT}, ask for accounts", "en", "notice"),
    ("Return for order {~ORDER_ID} is approved. Amount {~AMOUNT}.", "en", "sms"),
    ("Annual return filed for CIN {~CIN} on {~DATE}.", "en", "report"),
    ("Delivery to PIN {~PINCODE} takes 3 days.", "en", "sms"),
]

UPI = [
    ("{UPI} is my UPI, send {=amt} when free", "en", "chat"),
    ("Autopay mandate set for {UPI}, max Rs {=amt} a month.", "en", "sms"),
    ("Rs {=amt} received from {UPI} on 12 Jan.", "en", "sms"),
    ("Payment to {UPI} failed. Money will come back in 3 days.", "en", "sms"),
    ("Split the bill: {=first} pays {UPI}, rest pay {UPI}", "en", "chat"),
    ("chai wale ka upi {UPI} hai", "hinglish", "chat"),
    ("Invoice footer: pay by UPI ({UPI}) or cash", "en", "invoice"),
    ("wrong upi pe chala gaya, {UPI} tha sahi wala", "hinglish", "chat"),
    ("Payee {=name}, VPA: {UPI}, status: active", "en", "form"),
    ("subscribe karne ke liye {UPI} pe {=amt} bhejo", "hinglish", "chat"),
]

IFSC = [
    ("Beneficiary added: {=name}, {BANK_ACCOUNT}, {IFSC}.", "en", "sms"),
    ("Please pay the deposit to {=bank} account {BANK_ACCOUNT}, IFSC {IFSC}, by Friday.", "en", "email"),
    ("RTGS form\nTo: {=name}\nBank: {=bank}\nIFSC code: {IFSC}\nAccount no.: {BANK_ACCOUNT}", "en", "form"),
    ("The IFSC of my branch changed to {IFSC} after the merger.", "en", "email"),
    ("account {BANK_ACCOUNT} {=bank} ka hai, ifsc {IFSC} likhna", "hinglish", "chat"),
    ("EMI of Rs {=amt} will be debited from a/c {BANK_ACCOUNT}.", "en", "sms"),
    ("PF withdrawal to account {BANK_ACCOUNT} with IFSC {IFSC} was rejected.", "en", "sms"),
    ("Cancelled cheque details: {IFSC}, {BANK_ACCOUNT}, {=name}", "en", "form"),
]

MIXED = [
    ("Claim form for {=name}. Policy holder mobile {IN_PHONE}, Aadhaar {AADHAAR}, car {VEHICLE_REG}. "
     "Pay the garage at {UPI}.", "en", "form"),
    ("Rental agreement between {=name} (PAN {PAN}) and {=name} (Aadhaar {AADHAAR}). Rent goes to {BANK_ACCOUNT}, "
     "IFSC {IFSC}.", "en", "report"),
    ("New vendor {=name}: GSTIN {GSTIN}, PAN {PAN}, email {EMAIL}, phone {IN_PHONE}.", "en", "email"),
    ("Driver onboarding: {=name}, DL {DRIVING_LICENCE}, vehicle {VEHICLE_REG}, UPI {UPI}, phone {IN_PHONE}.", "en", "form"),
    ("sab details: naam {=name}, pan {PAN}, account {BANK_ACCOUNT}, ifsc {IFSC}, email {EMAIL}", "hinglish", "chat"),
    ("Foreign trip: {=name}, passport {PASSPORT}, voter ID {VOTER_ID} as backup, card {CARD}, phone {IN_PHONE}.", "en", "email"),
    ("Support ticket: {=name} cannot log in. Email {EMAIL}, phone {IN_PHONE}, last card used {CARD}. "
     "They shared VID {VID}.", "en", "report"),
    ("Scholarship list: 1. {=name}, {AADHAAR}, {BANK_ACCOUNT} 2. {=name}, {AADHAAR}, {BANK_ACCOUNT}", "en", "report"),
]

LLM = [
    ("Write a complaint email to the bank. My account is {BANK_ACCOUNT} and my phone is {IN_PHONE}.", "en", "prompt"),
    ("Turn this into a table: {=name}, {EMAIL}, {IN_PHONE}; {=name}, {EMAIL}, {IN_PHONE}", "en", "prompt"),
    ("Is this message a scam? 'Pay Rs {=amt} to {UPI} to release your parcel'", "en", "prompt"),
    ("Search results:\n[1] {=name}, PAN {PAN}\n[2] {=name}, voter ID {VOTER_ID}\nAnswer using only these.", "en", "prompt"),
    ("Debug this log line: ERROR user={EMAIL} card={CARD} status=declined", "en", "prompt"),
    ("Write SQL to insert this customer: name {=name}, aadhaar {AADHAAR}, phone {IN_PHONE}", "en", "prompt"),
    ("ye message english mein likh do: 'mera licence {DRIVING_LICENCE} kho gaya hai'", "hinglish", "prompt"),
    ("Draft an RTI application for {=name}, passport file {PASSPORT}, email {EMAIL}.", "en", "prompt"),
    ("Agent memory: user prefers UPI {UPI}; vehicle {VEHICLE_REG}; tax ID {GSTIN}.", "en", "prompt"),
    ("Make a payslip for {=name}, PAN {PAN}, account {BANK_ACCOUNT}, IFSC {IFSC}, salary Rs {=amt}.", "en", "prompt"),
]

NAMES_ADDRESSES = [
    ("Ship to: {=name}, {ADDRESS}", "en", "form"),
    ("Name: {=name}\nAddress: {ADDRESS}\nMobile: {IN_PHONE}", "en", "form"),
    ("I have moved. My new address is {ADDRESS}.", "en", "email"),
    ("Dear {=name}, your parcel will reach {ADDRESS} tomorrow.", "en", "sms"),
    ("{=name} and {=name} both signed the lease for {ADDRESS}.", "en", "report"),
    ("bhai ghar aa ja, address hai {ADDRESS}", "hinglish", "chat"),
    ("mera naam {=name} hai aur main {ADDRESS} mein rehta hu", "hinglish", "chat"),
    ("Meeting notes: {=name} will call {=name} about the loan.", "en", "report"),
    ("Regards,\n{=name}\n{IN_PHONE}", "en", "email"),
    ("Permanent address as per Aadhaar {AADHAAR}: {ADDRESS}", "en", "form"),
    ("Hi {=first}, can you send the file to {=name}?", "en", "chat"),
    ("Courier pickup from {ADDRESS}, ask for {=first}.", "en", "sms"),
    ("The nominee is {=name}, child of {=name}.", "en", "form"),
    ("Summarise: patient {=name}, lives at {ADDRESS}, phone {IN_PHONE}.", "en", "prompt"),
    ("{=first} ko bol dena ki {=first} aaj nahi aayega", "hinglish", "chat"),
    ("नाम: {=name}\nपता: {ADDRESS}", "hi", "form"),
    ("मेरा नाम {=name} है।", "hi", "statement"),
    ("कृपया सामान {ADDRESS} पर भेज दें।", "hi", "chat"),
    ("{=name} से बात हो गई है, वे कल आएंगे।", "hi", "chat"),
    ("Witness 1: {=name}\nWitness 2: {=name}\nPlace: {=city}", "en", "form"),
]

NAME_LOOKALIKE = [
    ("Bought {~BRAND} from the {=city} store for Rs {=amt}.", "en", "chat"),
    ("{~BRAND} ka naya ad dekha kya? {=city} mein har jagah hai", "hinglish", "chat"),
    ("The bus to {~PLACE} costs Rs {=amt} for a monthly pass.", "en", "notice"),
    ("{~PLACE} pe milte hai, budget {=amt} rs hai", "hinglish", "chat"),
    ("The {=city} office is closed for {~FESTIVAL}.", "en", "notice"),
    ("{=city} mein {~FESTIVAL} ki chhutti kab se hai?", "hinglish", "chat"),
    ("Add {~BRAND} to the supplier list for the {=city} canteen.", "en", "email"),
    ("Traffic is slow from {~PLACE} to {~PLACE}.", "en", "sms"),
    ("Sale on {~BRAND} this {~FESTIVAL}.", "en", "sms"),
    ("Summarise the news about {~BRAND} opening at {~PLACE}.", "en", "prompt"),
]
# Made-up shop and product names built on first names, plus public places and festivals. None is a person or a home.
BRANDS = ["Kiran Dairy Milk", "Priya Mango Pickle", "Lakshmi Agarbatti", "Meera Hair Oil", "Kavya Silks", "Deepak Fertiliser",
          "Anjali Masala", "Arjun Tea", "Swati Papad", "Neha Mehndi Cones", "Divya Soap", "Aditya Cement", "Pooja Matchbox",
          "Rohan Biscuits", "Nandini Curd", "Surya Bulbs"]
PLACES = ["Pune Junction", "Dadar Station", "Lalbagh Garden", "Hazratganj Metro Station", "Marina Beach", "Howrah Bridge",
          "Charminar", "Cubbon Park", "Sabarmati Riverfront", "Kochi Airport", "Hawa Mahal", "Victoria Memorial",
          "Rock Garden", "Majestic Bus Stand"]
FESTIVALS = ["Durga Puja", "Ganesh Chaturthi", "Lakshmi Puja", "Krishna Janmashtami", "Ram Navami", "Buddha Purnima",
             "Guru Nanak Jayanti", "Onam", "Pongal", "Bihu"]

# ------------------------------------------------------------------ names and addresses
MORE_FIRST = ["Aisha", "Balaji", "Chitra", "Dinesh", "Elango", "Gauri", "Hemant", "Indu", "Jaspreet", "Kabir", "Leela", "Mohammed",
              "Naveen", "Om", "Parvathi", "Qasim", "Rukmini", "Sourav", "Thomas", "Uma", "Venkatesh", "Wasim", "Yamini",
              "Lalrinpuii", "Bhupen", "Debjani", "Sandhya", "Murugan", "Nagesh", "Simran"]
MORE_LAST = ["Subramanian", "Mukherjee", "Gowda", "Hegde", "Shetty", "Chauhan", "Rathore", "Solanki", "Barua", "Saikia", "Mohanty",
             "Patnaik", "Ansari", "Qureshi", "D'Souza", "George", "Kaur", "Dhillon", "Tiwari", "Pandey", "Jadhav", "Pawar", "Naik",
             "Murugesan", "Krishnan", "Venkataraman", "Lepcha", "Hmar", "Ghosh", "Sinha"]
# city: (areas, first three digits of the PIN code)
CITY_AREAS = {
    "Pune": (["Kothrud", "Aundh", "Hadapsar", "Viman Nagar"], "411"),
    "Bengaluru": (["Indiranagar", "Jayanagar", "Whitefield", "Malleswaram"], "560"),
    "Chennai": (["Adyar", "T Nagar", "Velachery", "Anna Nagar"], "600"),
    "Kolkata": (["Salt Lake", "Behala", "Garia", "Ballygunge"], "700"),
    "Jaipur": (["Malviya Nagar", "Vaishali Nagar", "Mansarovar"], "302"),
    "Lucknow": (["Gomti Nagar", "Aliganj", "Indira Nagar"], "226"),
    "Kochi": (["Kakkanad", "Edappally", "Vyttila"], "682"),
    "Ahmedabad": (["Navrangpura", "Bopal", "Maninagar"], "380"),
    "Hyderabad": (["Kukatpally", "Madhapur", "Ameerpet"], "500"),
    "New Delhi": (["Laxmi Nagar", "Rohini", "Saket", "Dwarka"], "110"),
    "Patna": (["Kankarbagh", "Boring Road", "Rajendra Nagar"], "800"),
    "Bhopal": (["Arera Colony", "Kolar Road", "Shahpura"], "462"),
}
BUILDINGS = ["Sai Krupa Apartments", "Green Valley Society", "Shanti Niwas", "Lotus Residency", "Om Heights", "Silver Oak Towers",
             "Gokul Dham Society", "Palm Grove", "Sunrise Enclave", "Anand Bhavan"]
STREETS = ["MG Road", "Station Road", "Temple Street", "2nd Cross", "Link Road", "Church Street", "Ring Road", "Market Road",
           "7th Main", "College Road"]
HI_CITY_AREAS = {"जयपुर": ["मालवीय नगर", "मानसरोवर"], "लखनऊ": ["गोमती नगर", "अलीगंज"], "पटना": ["कंकड़बाग", "राजेंद्र नगर"],
                 "भोपाल": ["कोलार रोड", "शाहपुरा"], "नई दिल्ली": ["लक्ष्मी नगर", "रोहिणी"]}

# ------------------------------------------------------------------ Indian languages
# n: what each field is called. my / note / check: sentence frames ({X} = field, {V} = value). names: made-up names.
ORDER = ["AADHAAR", "VID", "PAN", "GSTIN", "UPI", "IFSC", "BANK_ACCOUNT", "IN_PHONE", "PASSPORT", "VOTER_ID", "DRIVING_LICENCE",
         "VEHICLE_REG", "EMAIL", "CARD", "NAME"]
LANGS = {
    "hi": {"n": ["आधार नंबर", "वर्चुअल आईडी", "पैन नंबर", "जीएसटी नंबर", "यूपीआई आईडी", "आईएफएससी कोड", "बैंक खाता संख्या", "मोबाइल नंबर",
                 "पासपोर्ट नंबर", "मतदाता पहचान पत्र संख्या", "ड्राइविंग लाइसेंस नंबर", "गाड़ी नंबर", "ईमेल", "कार्ड नंबर", "नाम"],
           "my": "{X} {V} है।", "note": "कृपया {X} {V} नोट करें।", "check": "{X} {V} की जाँच करें।",
           "names": ["प्रिया शर्मा", "राहुल वर्मा", "अनन्या मिश्रा", "सुरेश यादव", "नेहा गुप्ता", "विक्रम सिंह", "पूजा अग्रवाल", "संजय तिवारी"]},
    "mr": {"n": ["आधार क्रमांक", "व्हर्च्युअल आयडी", "पॅन क्रमांक", "जीएसटी क्रमांक", "यूपीआय आयडी", "आयएफएससी कोड", "बँक खाते क्रमांक", "मोबाईल क्रमांक",
                 "पासपोर्ट क्रमांक", "मतदार ओळखपत्र क्रमांक", "वाहन चालक परवाना क्रमांक", "गाडी क्रमांक", "ईमेल", "कार्ड क्रमांक", "नाव"],
           "my": "{X} {V} आहे.", "note": "कृपया {X} {V} नोंदवा.", "check": "{X} {V} तपासा.",
           "names": ["स्नेहा कुलकर्णी", "अमोल पवार", "गौरी देशपांडे", "नितीन जाधव", "मीनल जोशी", "सचिन पाटील", "वैशाली शिंदे", "प्रशांत नाईक"]},
    "ta": {"n": ["ஆதார் எண்", "மெய்நிகர் ஐடி", "பான் எண்", "ஜிஎஸ்டி எண்", "யுபிஐ ஐடி", "ஐஎஃப்எஸ்சி குறியீடு", "வங்கிக் கணக்கு எண்", "கைபேசி எண்",
                 "பாஸ்போர்ட் எண்", "வாக்காளர் அட்டை எண்", "ஓட்டுநர் உரிம எண்", "வாகன எண்", "மின்னஞ்சல்", "கார்டு எண்", "பெயர்"],
           "my": "என் {X} {V}.", "note": "தயவுசெய்து {X} {V} குறித்துக்கொள்ளுங்கள்.", "check": "{X} {V} சரிபார்க்கவும்.",
           "names": ["முருகன் செல்வம்", "கவிதா ராஜன்", "சரவணன் குமார்", "மீனா சுப்பிரமணியன்", "கார்த்திக் ராமன்", "லட்சுமி நாராயணன்", "பிரியா மோகன்", "அருண் வேலன்"]},
    "bn": {"n": ["আধার নম্বর", "ভার্চুয়াল আইডি", "প্যান নম্বর", "জিএসটি নম্বর", "ইউপিআই আইডি", "আইএফএসসি কোড", "ব্যাংক অ্যাকাউন্ট নম্বর", "মোবাইল নম্বর",
                 "পাসপোর্ট নম্বর", "ভোটার কার্ড নম্বর", "ড্রাইভিং লাইসেন্স নম্বর", "গাড়ির নম্বর", "ইমেল", "কার্ড নম্বর", "নাম"],
           "my": "আমার {X} {V}।", "note": "অনুগ্রহ করে {X} {V} লিখে রাখুন।", "check": "{X} {V} যাচাই করুন।",
           "names": ["সৌরভ মুখার্জি", "দেবযানী ঘোষ", "অনির্বাণ সেন", "মৌসুমী দাস", "রাহুল মণ্ডল", "তানিয়া রায়", "অমিত পাল", "শর্মিলা বসু"]},
    "te": {"n": ["ఆధార్ నంబర్", "వర్చువల్ ఐడి", "పాన్ నంబర్", "జీఎస్టీ నంబర్", "యూపీఐ ఐడి", "ఐఎఫ్ఎస్సీ కోడ్", "బ్యాంక్ ఖాతా నంబర్", "మొబైల్ నంబర్",
                 "పాస్‌పోర్ట్ నంబర్", "ఓటర్ కార్డు నంబర్", "డ్రైవింగ్ లైసెన్స్ నంబర్", "వాహన నంబర్", "ఈమెయిల్", "కార్డు నంబర్", "పేరు"],
           "my": "నా {X} {V}.", "note": "దయచేసి {X} {V} నమోదు చేయండి.", "check": "{X} {V} తనిఖీ చేయండి.",
           "names": ["వెంకటేష్ రెడ్డి", "లక్ష్మి నాయుడు", "సురేష్ రావు", "కవిత రాజు", "రమేష్ ప్రసాద్", "స్వాతి శర్మ", "నరేష్ వర్మ", "అనిత మూర్తి"]},
    "gu": {"n": ["આધાર નંબર", "વર્ચ્યુઅલ આઈડી", "પાન નંબર", "જીએસટી નંબર", "યુપીઆઈ આઈડી", "આઈએફએસસી કોડ", "બેંક ખાતા નંબર", "મોબાઇલ નંબર",
                 "પાસપોર્ટ નંબર", "મતદાર કાર્ડ નંબર", "ડ્રાઇવિંગ લાઇસન્સ નંબર", "ગાડી નંબર", "ઇમેઇલ", "કાર્ડ નંબર", "નામ"],
           "my": "{X} {V} છે.", "note": "કૃપા કરીને {X} {V} નોંધી લો.", "check": "{X} {V} ચકાસો.",
           "names": ["હિતેશ પટેલ", "કોમલ શાહ", "જીગ્નેશ મહેતા", "નિશા દેસાઈ", "ભાવેશ સોલંકી", "રીના ત્રિવેદી", "કેતન પરમાર", "મીના જોશી"]},
    "kn": {"n": ["ಆಧಾರ್ ಸಂಖ್ಯೆ", "ವರ್ಚುವಲ್ ಐಡಿ", "ಪ್ಯಾನ್ ಸಂಖ್ಯೆ", "ಜಿಎಸ್‌ಟಿ ಸಂಖ್ಯೆ", "ಯುಪಿಐ ಐಡಿ", "ಐಎಫ್‌ಎಸ್‌ಸಿ ಕೋಡ್", "ಬ್ಯಾಂಕ್ ಖಾತೆ ಸಂಖ್ಯೆ", "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ",
                 "ಪಾಸ್‌ಪೋರ್ಟ್ ಸಂಖ್ಯೆ", "ಮತದಾರರ ಗುರುತಿನ ಚೀಟಿ ಸಂಖ್ಯೆ", "ಚಾಲನಾ ಪರವಾನಗಿ ಸಂಖ್ಯೆ", "ವಾಹನ ಸಂಖ್ಯೆ", "ಇಮೇಲ್", "ಕಾರ್ಡ್ ಸಂಖ್ಯೆ", "ಹೆಸರು"],
           "my": "ನನ್ನ {X} {V}.", "note": "ದಯವಿಟ್ಟು {X} {V} ಬರೆದುಕೊಳ್ಳಿ.", "check": "{X} {V} ಪರಿಶೀಲಿಸಿ.",
           "names": ["ಮಂಜುನಾಥ್ ಗೌಡ", "ಸವಿತಾ ಹೆಗಡೆ", "ರವಿ ಶೆಟ್ಟಿ", "ಅನಿತಾ ರಾವ್", "ಸುರೇಶ್ ಭಟ್", "ಲತಾ ನಾಯಕ್", "ಪ್ರಕಾಶ್ ಕುಮಾರ್", "ದೀಪಾ ಪಾಟೀಲ್"]},
    "ml": {"n": ["ആധാർ നമ്പർ", "വെർച്വൽ ഐഡി", "പാൻ നമ്പർ", "ജിഎസ്ടി നമ്പർ", "യുപിഐ ഐഡി", "ഐഎഫ്എസ്സി കോഡ്", "ബാങ്ക് അക്കൗണ്ട് നമ്പർ", "മൊബൈൽ നമ്പർ",
                 "പാസ്പോർട്ട് നമ്പർ", "വോട്ടർ കാർഡ് നമ്പർ", "ഡ്രൈവിംഗ് ലൈസൻസ് നമ്പർ", "വാഹന നമ്പർ", "ഇമെയിൽ", "കാർഡ് നമ്പർ", "പേര്"],
           "my": "എന്റെ {X} {V} ആണ്.", "note": "ദയവായി {X} {V} കുറിച്ചെടുക്കുക.", "check": "{X} {V} പരിശോധിക്കുക.",
           "names": ["അനിൽ മേനോൻ", "രേവതി നായർ", "ജോസഫ് തോമസ്", "സിന്ധു പിള്ള", "രാജേഷ് കുമാർ", "ലക്ഷ്മി വാര്യർ", "ഫാത്തിമ ഹസ്സൻ", "വിനോദ് നമ്പ്യാർ"]},
    "pa": {"n": ["ਆਧਾਰ ਨੰਬਰ", "ਵਰਚੁਅਲ ਆਈਡੀ", "ਪੈਨ ਨੰਬਰ", "ਜੀਐੱਸਟੀ ਨੰਬਰ", "ਯੂਪੀਆਈ ਆਈਡੀ", "ਆਈਐੱਫਐੱਸਸੀ ਕੋਡ", "ਬੈਂਕ ਖਾਤਾ ਨੰਬਰ", "ਮੋਬਾਈਲ ਨੰਬਰ",
                 "ਪਾਸਪੋਰਟ ਨੰਬਰ", "ਵੋਟਰ ਕਾਰਡ ਨੰਬਰ", "ਡਰਾਈਵਿੰਗ ਲਾਇਸੈਂਸ ਨੰਬਰ", "ਗੱਡੀ ਨੰਬਰ", "ਈਮੇਲ", "ਕਾਰਡ ਨੰਬਰ", "ਨਾਮ"],
           "my": "{X} {V} ਹੈ।", "note": "ਕਿਰਪਾ ਕਰਕੇ {X} {V} ਨੋਟ ਕਰੋ।", "check": "{X} {V} ਦੀ ਜਾਂਚ ਕਰੋ।",
           "names": ["ਗੁਰਪ੍ਰੀਤ ਸਿੰਘ", "ਹਰਲੀਨ ਕੌਰ", "ਜਸਪ੍ਰੀਤ ਗਿੱਲ", "ਸਿਮਰਨ ਢਿੱਲੋਂ", "ਮਨਜੀਤ ਸੰਧੂ", "ਅਮਰਜੀਤ ਕੌਰ", "ਬਲਵਿੰਦਰ ਸਿੰਘ", "ਨਵਦੀਪ ਬਰਾੜ"]},
    "or": {"n": ["ଆଧାର ନମ୍ବର", "ଭର୍ଚୁଆଲ ଆଇଡି", "ପାନ ନମ୍ବର", "ଜିଏସଟି ନମ୍ବର", "ୟୁପିଆଇ ଆଇଡି", "ଆଇଏଫଏସସି କୋଡ", "ବ୍ୟାଙ୍କ ଖାତା ନମ୍ବର", "ମୋବାଇଲ ନମ୍ବର",
                 "ପାସପୋର୍ଟ ନମ୍ବର", "ଭୋଟର କାର୍ଡ ନମ୍ବର", "ଡ୍ରାଇଭିଂ ଲାଇସେନ୍ସ ନମ୍ବର", "ଗାଡ଼ି ନମ୍ବର", "ଇମେଲ", "କାର୍ଡ ନମ୍ବର", "ନାମ"],
           "my": "ମୋର {X} {V}।", "note": "ଦୟାକରି {X} {V} ଲେଖି ରଖନ୍ତୁ।", "check": "{X} {V} ଯାଞ୍ଚ କରନ୍ତୁ।",
           "names": ["ସୌମ୍ୟ ମହାନ୍ତି", "ପ୍ରିୟଙ୍କା ଦାସ", "ବିଜୟ ପଟ୍ଟନାୟକ", "ସୁଜାତା ସାହୁ", "ରାକେଶ ନାୟକ", "ମମତା ବେହେରା", "ଦେବାଶିଷ ପଣ୍ଡା", "ଲିପିକା ଜେନା"]},
}


def indic_templates() -> list[tuple[str, str, str]]:
    """80 per language: every field in four frames (56), then 24 short forms with a name and two fields."""
    out = []
    for lang, d in LANGS.items():
        name_word = d["n"][-1]
        fields = list(zip(ORDER[:-1], d["n"][:-1]))
        for label, word in fields:
            v = "{" + label + "}"
            out.append((f"{word}: {v}", lang, "form"))
            for frame in ("my", "note", "check"):
                out.append((d[frame].replace("{X}", word).replace("{V}", v), lang, "statement"))
        for i in range(24):
            (l1, w1), (l2, w2) = fields[i % 14], fields[(i + 1 + i // 14 * 4) % 14]
            out.append((f"{name_word}: {{=name}}\n{w1}: {{{l1}}}\n{w2}: {{{l2}}}", lang, "form"))
    return out
