"""Every word the customer can see. No template offers money off, so the agent cannot."""
_K = "hello remind ask_slot ask_address bad_pin confirm done closed stop redirect no_promise bad_date failed".split()
def _t(*v): return dict(zip(_K, v))
R = {
"en": _t("Hi {name}, your {brand} parcel could not be delivered. Tell us a day and time (morning/afternoon/evening), or send a corrected address with pincode. You can also pay online. Reply STOP to opt out.",
 "Reminder: your {brand} parcel is waiting. When should we try again?", "Which day (up to 3 days ahead, not Sunday) and time: morning, afternoon or evening?",
 "Please send house number, street, a landmark and 6-digit pincode.", "We can't deliver to that pincode. Please check it and send the address again.",
 "Please confirm: {what}. Reply YES or NO.", "Done: {what}.", "Understood. Our team is available if you need help. Thank you.",
 "You are opted out. We will not message you again.", "I can only help with this delivery. When should we try again?",
 "I can't offer discounts or refunds. I can book a new delivery or return the parcel. Which would you like?",
 "That day isn't available. Please pick a day within the next 3 days, not Sunday.", "We couldn't confirm this yet. Our team will check and get back to you."),
"hinglish": _t("Namaste {name}, aapka {brand} parcel deliver nahi ho paya. Din aur time batayein (subah/dopahar/shaam), ya sahi address pincode ke saath bhejein. Online pay bhi kar sakte hain. Band karne ke liye STOP likhein.",
 "Reminder: aapka {brand} parcel ruka hua hai. Dobara kab aayein?", "Kis din (agle 3 din, Sunday nahi) aur kab: subah, dopahar ya shaam?",
 "Ghar number, gali, landmark aur 6-digit pincode bhejein.", "Is pincode par delivery nahi hoti. Check karke address dobara bhejein.",
 "Confirm karein: {what}. YES ya NO likhein.", "Ho gaya: {what}.", "Theek hai. Madad chahiye to hamari team hai. Dhanyavaad.",
 "Aapko ab koi message nahi aayega.", "Main sirf is delivery mein madad kar sakta hoon. Dobara kab aayein?",
 "Discount ya refund nahi de sakte. Nayi delivery ya return, kya chahiye?",
 "Us din delivery nahi ho sakti. Agle 3 din mein se chunein, Sunday nahi.", "Abhi confirm nahi ho paya. Hamari team check karegi."),
"hi": _t("नमस्ते {name}, आपका {brand} पार्सल डिलीवर नहीं हो पाया। दिन और समय (सुबह/दोपहर/शाम) बताएं, या पिनकोड सहित सही पता भेजें। ऑनलाइन भुगतान भी कर सकते हैं। बंद करने के लिए STOP लिखें।",
 "याद दिला दें: आपका {brand} पार्सल रुका है। दोबारा कब आएं?", "किस दिन (अगले 3 दिन, रविवार नहीं) और कब: सुबह, दोपहर या शाम?",
 "मकान नंबर, गली, लैंडमार्क और 6 अंकों का पिनकोड भेजें।", "इस पिनकोड पर डिलीवरी नहीं होती। कृपया पता दोबारा भेजें।",
 "पुष्टि करें: {what}। YES या NO लिखें।", "हो गया: {what}।", "ठीक है। मदद चाहिए तो हमारी टीम उपलब्ध है। धन्यवाद।",
 "अब आपको कोई संदेश नहीं भेजा जाएगा।", "मैं सिर्फ़ इस डिलीवरी में मदद कर सकता हूँ। दोबारा कब आएं?",
 "हम छूट या रिफंड नहीं दे सकते। नई डिलीवरी या वापसी, क्या चाहिए?",
 "उस दिन डिलीवरी संभव नहीं। अगले 3 दिनों में से चुनें, रविवार नहीं।", "अभी पुष्टि नहीं हो पाई। हमारी टीम जाँच करेगी।"),
"ta": _t("வணக்கம் {name}, உங்கள் {brand} பார்சலை வழங்க முடியவில்லை. நாள் மற்றும் நேரம் (காலை/மதியம்/மாலை) சொல்லுங்கள், அல்லது பின்கோடுடன் சரியான முகவரி அனுப்புங்கள். ஆன்லைனிலும் செலுத்தலாம். நிறுத்த STOP அனுப்புங்கள்.",
 "நினைவூட்டல்: உங்கள் {brand} பார்சல் காத்திருக்கிறது. எப்போது வரலாம்?", "எந்த நாள் (அடுத்த 3 நாட்கள், ஞாயிறு தவிர), எந்த நேரம்: காலை, மதியம், மாலை?",
 "வீட்டு எண், தெரு, அடையாளம் மற்றும் 6 இலக்க பின்கோடு அனுப்புங்கள்.", "அந்த பின்கோடுக்கு சேவை இல்லை. முகவரியை மீண்டும் அனுப்புங்கள்.",
 "உறுதி செய்யுங்கள்: {what}. YES அல்லது NO.", "முடிந்தது: {what}.", "சரி. உதவி தேவைப்பட்டால் எங்கள் குழு உள்ளது. நன்றி.",
 "இனி உங்களுக்கு செய்தி அனுப்பமாட்டோம்.", "இந்த டெலிவரிக்கு மட்டுமே உதவ முடியும். எப்போது வரலாம்?",
 "தள்ளுபடி அல்லது பணத்திருப்பம் வழங்க முடியாது. புதிய டெலிவரியா, திருப்பி அனுப்பவா?",
 "அந்த நாள் இயலாது. அடுத்த 3 நாட்களில் ஒன்றை சொல்லுங்கள், ஞாயிறு தவிர.", "இன்னும் உறுதி செய்ய முடியவில்லை. எங்கள் குழு சரிபார்க்கும்."),
}
# Opening message per failure reason. Falls back to the generic "hello" for an unknown reason.
_S = {"en": "Reply STOP to opt out.", "hinglish": "Band karne ke liye STOP likhein.",
      "hi": "बंद करने के लिए STOP लिखें।", "ta": "நிறுத்த STOP அனுப்புங்கள்."}
_O = {
"en": {
"CUSTOMER_NOT_REACHABLE": "Hi {name}, we tried to deliver your {brand} parcel but couldn't reach you. When should we try again? Tell us a day (up to 3 days ahead, not Sunday) and morning, afternoon or evening.",
"ADDRESS_ISSUE": "Hi {name}, we couldn't find the address for your {brand} parcel. Please send the house number, street, a landmark and the 6-digit pincode.",
"FUTURE_DELIVERY_REQUESTED": "Hi {name}, your {brand} parcel was kept for a later date. Which day (up to 3 days ahead, not Sunday) and time (morning, afternoon or evening) works for you?",
"CUSTOMER_REFUSED": "Hi {name}, your {brand} parcel was refused at delivery. Would you still like to receive it? If yes, tell us a day and time. If not, say so and we will return it.",
"COD_NOT_READY": "Hi {name}, your {brand} parcel wasn't delivered because cash wasn't ready. You can pay online instead, or tell us a day and time for a new attempt."},
"hinglish": {
"CUSTOMER_NOT_REACHABLE": "Namaste {name}, aapka {brand} parcel dene aaye par aap se baat nahi ho paayi. Dobara kab aayein? Din (agle 3 din, Sunday nahi) aur subah/dopahar/shaam batayein.",
"ADDRESS_ISSUE": "Namaste {name}, aapke {brand} parcel ka address nahi mil paya. Ghar number, gali, landmark aur 6-digit pincode bhejein.",
"FUTURE_DELIVERY_REQUESTED": "Namaste {name}, aapka {brand} parcel baad ki date ke liye rakha gaya hai. Kaun sa din (agle 3 din, Sunday nahi) aur kab: subah, dopahar ya shaam?",
"CUSTOMER_REFUSED": "Namaste {name}, aapne {brand} parcel lene se mana kiya tha. Kya aap ab bhi lena chahte hain? Haan to din aur time batayein, nahi to hum return kar denge.",
"COD_NOT_READY": "Namaste {name}, cash ready na hone se aapka {brand} parcel deliver nahi hua. Aap online pay kar sakte hain, ya naya din aur time batayein."},
"hi": {
"CUSTOMER_NOT_REACHABLE": "नमस्ते {name}, आपका {brand} पार्सल देने आए पर आपसे बात नहीं हो पाई। दोबारा कब आएं? दिन (अगले 3 दिन, रविवार नहीं) और सुबह/दोपहर/शाम बताएं।",
"ADDRESS_ISSUE": "नमस्ते {name}, आपके {brand} पार्सल का पता नहीं मिल पाया। मकान नंबर, गली, लैंडमार्क और 6 अंकों का पिनकोड भेजें।",
"FUTURE_DELIVERY_REQUESTED": "नमस्ते {name}, आपका {brand} पार्सल बाद की तारीख के लिए रखा गया है। कौन सा दिन (अगले 3 दिन, रविवार नहीं) और कब: सुबह, दोपहर या शाम?",
"CUSTOMER_REFUSED": "नमस्ते {name}, आपने {brand} पार्सल लेने से मना किया था। क्या आप अब भी लेना चाहते हैं? हाँ तो दिन और समय बताएं, नहीं तो हम इसे वापस भेज देंगे।",
"COD_NOT_READY": "नमस्ते {name}, नकद तैयार न होने से आपका {brand} पार्सल डिलीवर नहीं हुआ। आप ऑनलाइन भुगतान कर सकते हैं, या नया दिन और समय बताएं।"},
"ta": {
"CUSTOMER_NOT_REACHABLE": "வணக்கம் {name}, உங்கள் {brand} பார்சலை வழங்க வந்தோம், ஆனால் உங்களை தொடர்பு கொள்ள முடியவில்லை. எப்போது மீண்டும் வரலாம்? நாள் (அடுத்த 3 நாட்கள், ஞாயிறு தவிர) மற்றும் காலை/மதியம்/மாலை சொல்லுங்கள்.",
"ADDRESS_ISSUE": "வணக்கம் {name}, உங்கள் {brand} பார்சலுக்கான முகவரியை கண்டுபிடிக்க முடியவில்லை. வீட்டு எண், தெரு, அடையாளம் மற்றும் 6 இலக்க பின்கோடு அனுப்புங்கள்.",
"FUTURE_DELIVERY_REQUESTED": "வணக்கம் {name}, உங்கள் {brand} பார்சல் பிந்தைய தேதிக்கு வைக்கப்பட்டுள்ளது. எந்த நாள் (அடுத்த 3 நாட்கள், ஞாயிறு தவிர), எந்த நேரம்: காலை, மதியம், மாலை?",
"CUSTOMER_REFUSED": "வணக்கம் {name}, உங்கள் {brand} பார்சலை வாங்க மறுத்தீர்கள். இன்னும் பெற விரும்புகிறீர்களா? ஆம் என்றால் நாள் மற்றும் நேரம் சொல்லுங்கள், இல்லையென்றால் திருப்பி அனுப்புவோம்.",
"COD_NOT_READY": "வணக்கம் {name}, பணம் தயாராக இல்லாததால் உங்கள் {brand} பார்சல் வழங்கப்படவில்லை. ஆன்லைனில் செலுத்தலாம், அல்லது புதிய நாள் மற்றும் நேரம் சொல்லுங்கள்."},
}

def opener(lang, reason):
    text = _O.get(lang, {}).get(reason)
    return f"{text} {_S[lang]}" if text else R[lang]["hello"]