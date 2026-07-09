const translations = {
    en: {
        logo_text: "Imam Husain Campaign for Blood Donation",
        welcome_title: "Welcome to the Donor Portal",
        welcome_desc: "Your platform for scheduling, monitoring, and streamlining your blood donation journey.",
        est_wait_label: "Estimated Waiting Time",
        minutes: "minutes",
        live_status_label: "Your Live Progress",
        step_reg: "Registration",
        step_screen: "Medical Screening",
        step_donation: "Blood Donation",
        step_recovery: "Recovery Zone",
        history_title: "Your Donation History",
        th_date: "Date",
        th_location: "Location",
        th_status: "Status",
        status_success: "Successful",
        
        // Registration Screen Parameters
        reg_title: "Donor Registration",
        reg_subtitle: "Create your account and submit your initial history screening",
        lbl_name: "Full Name",
        lbl_email: "Email Address",
        lbl_password: "Password",
        lbl_phone: "Contact Number",
        lbl_dob: "Date of Birth",
        lbl_gender: "Gender",
        opt_select: "Select gender",
        opt_male: "Male",
        opt_female: "Female",
        lbl_period_date: "Date of your Last Menstrual Period (LMP)",
        period_note: "For compliance safety monitoring; donation requires separation intervals.",
        reg_history_header: "Initial History Input",
        lbl_bloodtype: "Blood Type (If known)",
        opt_unknown: "Unknown / Not Checked",
        lbl_past_donations: "Number of Past Donations",
        btn_register: "Complete Registration",
        lbl_cpr: "CPR / National ID Number",
        lbl_cpr_placeholder: "e.g. 950501123",

        // AI / misc
        ai_estimate_label: "AI Estimate",

        // Landing Page
        hero_title: "Give Blood, Give Life",
        hero_desc: "Register in seconds, get an AI-powered estimate of your wait time, and track your donation journey live — from registration to recovery.",
        hero_cta_register: "Register to Donate",
        hero_cta_track: "Track My Ticket",
        hero_cta_login: "Staff Login",
        feature1_title: "AI Wait-Time Predictions",
        feature1_desc: "Our system learns from real event data to estimate exactly how long each stage will take.",
        feature2_title: "Live Queue Tracking",
        feature2_desc: "Follow your progress in real time, from registration through recovery, on any device.",
        feature3_title: "Secure & Role-Based",
        feature3_desc: "Donor, doctor, and volunteer accounts each see only what they need, protected by secure login.",
        
        // Medical Validation Notices
        err_period_unsafe: "🚨 Safety Notice: For your medical safety, donation is restricted during or within 1 week after your period. Please register once this window passes.",
        err_period_approaching: "🚨 Safety Notice: Donation is restricted within 1 week before your upcoming period due to fluctuating hemoglobin levels. Please schedule after your cycle completes.",
        
        // Login Screen Parameters
        login_title: "Donor Login",
        login_subtitle: "Log in to track your live queue status and check donation history",
        btn_login: "Log In",
        text_no_account: "Don't have an account?",
        link_register: "Register Here",
        
        // Doctor Dashboard Parameters
        doc_search_title: "Find Active Donor",
        btn_search: "Search",
        doc_form_title: "Vitals & Screening Evaluation",
        badge_doctor: "Medical Personnel Only",
        lbl_bp: "Blood Pressure (mmHg)",
        lbl_hb: "Hemoglobin Level (g/dL)",
        lbl_pulse: "Heart Rate (BPM)",
        lbl_weight: "Weight (kg)",
        lbl_eligibility: "Eligibility Status",
        opt_eligible: "Eligible to Donate",
        opt_deferred: "Deferred / Temporary Reject",
        lbl_doc_notes: "Doctor Assessment Notes",
        btn_save_vitals: "Submit Medical Records",
        
        // Doctor Navigation Tabs, Form Selectors & Labels
        lbl_queue_no: "(#) Queue Ticket Number",
        vol_notes_placeholder: "Enter clinical assessment notes...",
        tab_vitals_form: "🩺 Vitals Form",
        tab_hb_tracker: "📊 Hemoglobin & Fitness Tracker",
        
        // Volunteer Dashboard Parameters
        vol_title: "Volunteer Dashboard",
        vol_subtitle: "Monitor campaign statistics and live process tracks",
        badge_volunteer: "Campaign Volunteer",
        vol_search_title: "Search Active Donors",
        vol_search_placeholder: "Search by Name, Ticket #, Phone, or CPR...",
        btn_clear: "Clear",
        th_qno: "Queue No.",
        th_checkpoint: "Current Checkpoint",
        th_actions: "Live Actions",
        btn_advance: "Advance ➡️",

        // Volunteer Navigation Sub-Tabs
        tab_stats: "📈 Statistics Summary",
        tab_queue: "📋 Live Queue",

        // Live Dashboard Metric Grid Cards
        stat_collected: "Blood Units Collected",
        stat_registered: "Total Registered Donors",
        stat_failed: "Deferred / Failed",
        stat_waiting: "Currently in Queue",

        // Public Waiting Room Display Board Parameters
        board_title: "Live Queue Status Board",
        board_subtitle: "Please wait for your ticket number to be displayed under the respective station.",
        now_serving: "Now Serving",

        // Live Donor Portal Parameters
        donor_welcome: "Hello, Donor!",
        donor_subtitle: "Track your live progress and estimated waiting times below.",
        current_station: "Your Current Station",
        waiting_status: "Waiting to be called..."
    },
    ar: {
        logo_text: "حملة الإمام الحسين (ع) للتبرع بالدم",
        welcome_title: "مرحباً بك في بوابة المتبرعين",
        welcome_desc: "منصتك لتنظيم ومراقبة وتسهيل رحلة التبرع بالدم الخاصة بك.",
        est_wait_label: "وقت الانتظار المتوقع",
        minutes: "دقيقة",
        live_status_label: "حالة التقدم المباشرة",
        step_reg: "التسجيل الإلكتروني",
        step_screen: "الفحص الطبي والاستشارة",
        step_donation: "التبرع بالدم",
        step_recovery: "منطقة الاستراحة والتعافي",
        history_title: "سجل التبرع الخاص بك",
        th_date: "التاريخ",
        th_location: "الموقع / المركز",
        th_status: "الحالة",
        status_success: "ناجحة",
        
        // Registration Screen Parameters
        reg_title: "تسجيل متبرع جديد",
        reg_subtitle: "أنشئ حسابك وأدخل بيانات الفحص المبدئي الخاص بك",
        lbl_name: "الاسم الكامل",
        lbl_email: "البريد الإلكتروني",
        lbl_password: "كلمة المرور",
        lbl_phone: "رقم التواصل",
        lbl_dob: "تاريخ الميلاد",
        lbl_gender: "الجنس",
        opt_select: "اختر الجنس",
        opt_male: "ذكر",
        opt_female: "أنثى",
        lbl_period_date: "تاريخ آخر دورة شهرية (LMP)",
        period_note: "لمعايير السلامة الطبية؛ يتطلب التبرع فترات متباعدة محددة.",
        reg_history_header: "بيانات السجل التاريخي للتبرع",
        lbl_bloodtype: "فصيلة الدم (إن وجدت)",
        opt_unknown: "غير معروفة / لم يتم الفحص مسبقاً",
        lbl_past_donations: "عدد التبرعات السابقة",
        btn_register: "إتمام عملية التسجيل",
        lbl_cpr: "الرقم الشخصي / رقم الهوية",
        lbl_cpr_placeholder: "مثال: 950501123",

        // AI / misc
        ai_estimate_label: "تقدير الذكاء الاصطناعي",

        // Landing Page
        hero_title: "تبرع بالدم، أعطِ الحياة",
        hero_desc: "سجّل خلال ثوانٍ، واحصل على تقدير وقت الانتظار بواسطة الذكاء الاصطناعي، وتابع رحلة تبرعك مباشرة من التسجيل حتى التعافي.",
        hero_cta_register: "سجّل للتبرع",
        hero_cta_track: "تتبّع رقم دوري",
        hero_cta_login: "دخول الكادر",
        feature1_title: "تقديرات ذكية لوقت الانتظار",
        feature1_desc: "يتعلم نظامنا من بيانات الحملات الفعلية لتقدير الوقت اللازم لكل مرحلة بدقة.",
        feature2_title: "متابعة مباشرة للطابور",
        feature2_desc: "تابع تقدمك لحظة بلحظة، من التسجيل وحتى التعافي، من أي جهاز.",
        feature3_title: "آمن ومصنّف حسب الصلاحيات",
        feature3_desc: "يرى كل من المتبرع والطبيب والمتطوع فقط ما يخصه، بحماية تسجيل دخول آمنة.",
        
        // Medical Validation Notices
        err_period_unsafe: "🚨 تنويه سلامة طبي: لحمايتك الصحية، لا يُسمح بالتبرع بالدم خلال فترة الدورة الشهرية أو بعد انتهائها بأقل من أسبوع. يرجى التسجيل بعد انقضاء هذه الفترة.",
        err_period_approaching: "🚨 تنويه سلامة طبي: يمنع التبرع بالدم قبل أسبوع واحد من الدورة الشهرية القادمة لتجنب انخفاض نسبة الهيموجلوبين. يرجى مراجعتنا بعد انتهاء دورتك الحالية.",
        
        // Login Screen Parameters
        login_title: "تسجيل دخول المتبرع",
        login_subtitle: "سجل الدخول لمتابعة حالة دورك في الطابور المباشر والاطلاع على سجل تبرعاتك",
        btn_login: "تسجيل الدخول",
        text_no_account: "ليس لديك حساب؟",
        link_register: "سجل هنا",
        
        // Doctor Screen Parameters
        doc_search_title: "البحث عن متبرع نشط",
        btn_search: "بحث",
        doc_form_title: "تقييم العلامات الحيوية والفحص الطبي",
        badge_doctor: "للكادر الطبي فقط",
        lbl_bp: "ضغط الدم (mmHg)",
        lbl_hb: "نسبة الهيموجلوبين (g/dL)",
        lbl_pulse: "نبضات القلب (BPM)",
        lbl_weight: "الوزن (كجم)",
        lbl_eligibility: "حالة الأهلية الطبية",
        opt_eligible: "مؤهل للتبرع بالدم",
        opt_deferred: "مؤجل / غير لائق طبياً مؤقتاً",
        lbl_doc_notes: "ملاحظات وتوصيات الطبيب",
        btn_save_vitals: "إرسال البيانات الطبية",
        
        // Doctor Navigation Tabs, Form Selectors & Labels
        lbl_queue_no: "رقم دور الطابور (#)",
        vol_notes_placeholder: "أدخل ملاحظات التقييم الطبي...",
        tab_vitals_form: "🩺 استمارة العلامات الحيوية",
        tab_hb_tracker: "📊 فحص الهيموجلوبين واللياقة",
        
        // Volunteer Dashboard Parameters
        vol_title: "لوحة تحكم المتطوع",
        vol_subtitle: "متابعة إحصائيات الحملة ومسارات العمل المباشرة",
        badge_volunteer: "متطوع الحملة",
        vol_search_title: "البحث عن المتبرعين النشطين",
        vol_search_placeholder: "ابحث بالاسم، رقم الدور، الهاتف، أو الرقم الشخصي...",
        btn_clear: "مسح التصفية",
        th_qno: "رقم الدور",
        th_checkpoint: "نقطة التفتيش الحالية",
        th_actions: "الإجراءات الفورية",
        btn_advance: "ترقية الدور ➡️",

        // Volunteer Navigation Sub-Tabs
        tab_stats: "📈 ملخص الإحصائيات",
        tab_queue: "📋 قائمة الانتظار المباشرة",

        // Live Dashboard Metric Grid Cards
        stat_collected: "وحدات الدم المجمعة",
        stat_registered: "إجمالي المتبرعين المسجلين",
        stat_failed: "الحالات المؤجلة / المرفوضة",
        stat_waiting: "قيد الانتظار حالياً",

        // Public Waiting Room Display Board Parameters
        board_title: "شاشة عرض طابور الانتظار المباشر",
        board_subtitle: "يرجى الانتظار حتى يظهر رقم دورك تحت المحطة المخصصة.",
        now_serving: "يتم خدمته الآن",

        // Live Donor Portal Parameters
        donor_welcome: "مرحباً بك، أيها المتبرع!",
        donor_subtitle: "تابع تقدمك المباشر وأوقات الانتظار المتوقعة أدناه.",
        current_station: "محطتك الحالية",
        waiting_status: "في انتظار مناداتك..."
    }
};

function changeLanguage(lang) {
    localStorage.setItem("preferredLang", lang);
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";

    const currentLangBtn = document.getElementById("current-lang");
    if (currentLangBtn) {
        currentLangBtn.textContent = lang === "ar" ? "العربية 🌐" : "English 🌐";
    }

    const textElements = document.querySelectorAll("[data-i18n]");
    textElements.forEach(element => {
        const translationKey = element.getAttribute("data-i18n");
        if (translations[lang] && translations[lang][translationKey]) {
            if (element.tagName === "INPUT" || element.tagName === "TEXTAREA") {
                element.placeholder = translations[lang][translationKey];
            } else {
                element.textContent = translations[lang][translationKey];
            }
        }
    });
}

document.querySelectorAll("#lang-options a").forEach(anchor => {
    anchor.addEventListener("click", function(event) {
        event.preventDefault();
        const selectedLanguage = this.getAttribute("data-lang");
        changeLanguage(selectedLanguage);
    });
});

document.addEventListener("DOMContentLoaded", () => {
    const initialLang = localStorage.getItem("preferredLang") || "en";
    changeLanguage(initialLang);
});