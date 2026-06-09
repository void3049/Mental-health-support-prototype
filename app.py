import csv
from pathlib import Path

import streamlit as st

HOSPITALS_FILE = Path(__file__).parent / "hospitals.csv"

# About 30 major cities for the hospital navigation dropdown.
MAJOR_CITY_OPTIONS = [
    "Beijing",
    "Changchun",
    "Changsha",
    "Chengdu",
    "Chongqing",
    "Dalian",
    "Fuzhou",
    "Guangzhou",
    "Guiyang",
    "Hangzhou",
    "Harbin",
    "Hefei",
    "Jinan",
    "Kunming",
    "Lanzhou",
    "Nanchang",
    "Nanjing",
    "Nanning",
    "Qingdao",
    "Shanghai",
    "Shenyang",
    "Shenzhen",
    "Shijiazhuang",
    "Taiyuan",
    "Tianjin",
    "Urumqi",
    "Wuhan",
    "Xiamen",
    "Xi'an",
    "Zhengzhou",
]

# Keywords for simple categorization (English + Chinese). Not medical diagnosis.
CATEGORY_KEYWORDS = {
    "Stress": [
        # English
        "stress", "stressed", "overwhelmed", "pressure", "burnout", "tense",
        "deadline", "workload", "exhausted",
        # Chinese (压力 = stress)
        "压力", "压力大", "紧张", "很累", "累死了", "崩溃", "承受不住",
    ],
    "Sleep-related concern": [
        # English
        "sleep", "insomnia", "tired", "fatigue", "nightmare", "restless",
        "can't sleep", "cannot sleep", "awake", "drowsy",
        # Chinese (睡不着 / 失眠 = sleep)
        "睡不着", "失眠", "睡不好", "入睡困难", "没法睡", "熬夜", "噩梦",
    ],
    "Low mood": [
        # English
        "sad", "depressed", "hopeless", "empty", "lonely", "down", "low",
        "unmotivated", "crying", "worthless", "gloomy",
        # Chinese (难过 / 情绪低落 = low mood)
        "难过", "情绪低落", "伤心", "郁闷", "沮丧", "低落", "不开心",
        "绝望", "孤独", "没动力", "想哭", "空虚",
    ],
    "Anxiety/Panic": [
        # English
        "anxious", "anxiety", "panic", "worried", "worry", "fear", "nervous",
        "racing heart", "breathless", "dread", "on edge",
        # Chinese (焦虑 / 恐慌 = anxiety / panic)
        "焦虑", "恐慌", "担心", "害怕", "不安", "心慌", "惊恐", "紧张不安",
    ],
}

# Emoji shown next to each category in results.
CATEGORY_ICONS = {
    "Stress": "😓",
    "Sleep-related concern": "😴",
    "Low mood": "🌧️",
    "Anxiety/Panic": "💓",
    "General concern": "💬",
}

# Details shown for each category after analysis (not medical advice).
CATEGORY_DETAILS = {
    "Stress": {
        "relates_to": [
            "Heavy workload or deadlines",
            "Feeling under pressure or overwhelmed",
            "Burnout or mental exhaustion",
        ],
        "support_type": (
            "School counselor, peer support group, or stress-management "
            "resources (relaxation tips, time-management help)"
        ),
        "seek_professional_when": (
            "Stress keeps affecting your sleep, school or work, relationships, "
            "or daily routine—and self-care ideas do not seem to help after a while."
        ),
        "gentle_suggestion": (
            "Try a short break: stretch, drink water, or take a few slow breaths. "
            "Write down one small next step so tasks feel less overwhelming."
        ),
    },
    "Sleep-related concern": {
        "relates_to": [
            "Trouble falling or staying asleep",
            "Feeling tired even after resting",
            "Nightmares or restless nights",
        ],
        "support_type": (
            "Sleep hygiene guides, school nurse or wellness office, "
            "or a brief check-in with a counselor about sleep habits"
        ),
        "seek_professional_when": (
            "Sleep problems last several weeks, you feel exhausted most days, "
            "or poor sleep makes school, work, or mood much harder to manage."
        ),
        "gentle_suggestion": (
            "Try a calm wind-down (dim lights, no screens for 30 minutes, same bedtime). "
            "Small routine changes can help over time."
        ),
    },
    "Low mood": {
        "relates_to": [
            "Feeling sad, empty, or down for a while",
            "Loneliness or pulling away from others",
            "Low motivation or loss of interest in usual activities",
        ],
        "support_type": (
            "Talking with someone you trust, peer support, or a school counselor "
            "for general emotional support"
        ),
        "seek_professional_when": (
            "Low mood lasts more than about two weeks, you often feel hopeless, "
            "or you stop enjoying things that used to matter to you."
        ),
        "gentle_suggestion": (
            "Send a short message to someone you trust. "
            "A small walk outside or one activity you used to enjoy may help a little."
        ),
    },
    "Anxiety/Panic": {
        "relates_to": [
            "Frequent worry or racing thoughts",
            "Physical signs of anxiety (tight chest, restlessness)",
            "Panic-like episodes or feeling constantly on edge",
        ],
        "support_type": (
            "Grounding and breathing exercises, school counselor, "
            "or mental health counseling for coping skills"
        ),
        "seek_professional_when": (
            "Worry or panic happens often, feels very intense, or gets in the way of "
            "school, sleep, friendships, or leaving home."
        ),
        "gentle_suggestion": (
            "Ground yourself: name 5 things you see, 4 you feel, 3 you hear. "
            "Slow breathing (inhale 4 counts, exhale 6) can ease body tension."
        ),
    },
    "General concern": {
        "relates_to": [
            "Mixed or hard-to-name feelings",
            "General worry about your wellbeing",
            "Not sure which label fits—but something feels off",
        ],
        "support_type": (
            "Trusted adult (family, teacher, mentor), general wellness resources, "
            "or a counselor for an open conversation"
        ),
        "seek_professional_when": (
            "Feelings stay with you, grow stronger, or feel too heavy to handle alone—"
            "even if you are not sure what to call them."
        ),
        "gentle_suggestion": (
            "Your feelings are valid. Journaling for a few minutes may help you notice patterns. "
            "Talking with someone you trust is a good next step."
        ),
    },
}


def categorize_feelings(text: str) -> list[str]:
    """Return matching categories based on keywords; default to General concern."""
    # lower() helps English matching; Chinese is unchanged by .lower()
    normalized = text.lower()
    matches = []

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in normalized for keyword in keywords):
            matches.append(category)

    if not matches:
        return ["General concern"]

    return matches


def show_disclaimer() -> None:
    """Display a highly visible disclaimer at the top of the page."""
    st.warning(
        "⚠️ **Important:** This tool does **not** provide medical diagnosis or treatment. "
        "It is for reflection and general ideas only."
    )


def show_bullet_list(items: list[str]) -> None:
    """Show a simple bullet list in Markdown."""
    for item in items:
        st.markdown(f"- {item}")


def show_category_result(category: str) -> None:
    """Show one category card with support info (not a diagnosis)."""
    icon = CATEGORY_ICONS.get(category, "💬")
    details = CATEGORY_DETAILS[category]

    st.markdown(f"### {icon} {category}")
    st.caption("General information based on keywords in your message—not a diagnosis.")

    st.markdown("#### What this concern may relate to")
    st.markdown(
        "People who mention similar feelings often talk about things like:"
    )
    show_bullet_list(details["relates_to"])

    st.markdown("#### Suggested support type")
    st.info(details["support_type"])

    st.markdown("#### When you may consider seeking professional help")
    st.markdown(
        f"You might consider speaking with a counselor, doctor, or other trained "
        f"professional **if**: {details['seek_professional_when']}"
    )

    with st.expander("Optional: gentle self-care idea", expanded=False):
        st.markdown(details["gentle_suggestion"])


def load_hospitals() -> list[dict[str, str]]:
    """Read all hospital rows from hospitals.csv."""
    if not HOSPITALS_FILE.exists():
        return []

    with HOSPITALS_FILE.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def filter_hospitals_by_city(
    hospitals: list[dict[str, str]],
    city: str,
) -> list[dict[str, str]]:
    """Return hospitals that match the city chosen in the dropdown."""
    return [hospital for hospital in hospitals if hospital["city"] == city]


def show_hospital_card(hospital: dict[str, str]) -> None:
    """Show one hospital as a simple card."""
    st.markdown(f"### 🏥 {hospital['name']}")
    st.markdown(f"**City:** {hospital['city']}")
    st.markdown(f"**District:** {hospital['district']}")
    st.markdown(f"**Department:** {hospital['department']}")
    st.markdown(f"**Specialty:** {hospital['specialty']}")

    address = hospital.get("address", "").strip()
    phone = hospital.get("phone", "").strip()
    website = hospital.get("website", "").strip()

    if address:
        st.markdown(f"**Address:** {address}")
    if phone:
        st.markdown(f"**Phone:** {phone}")
    if website:
        st.markdown(f"**Website:** {website}")

    verified = hospital.get("verified", "").strip()
    if verified.lower() == "needs verification":
        st.warning("⚠️ Needs Verification")
    elif verified:
        st.caption(f"Data status: {verified}")


def show_hospital_disclaimer() -> None:
    """Show a visible disclaimer before hospital recommendations."""
    st.warning(
        "Hospital information shown below is provided for educational and prototype "
        "purposes only. Information may be incomplete, outdated, or require verification "
        "from official hospital sources before use.\n\n"
        "This prototype does not recommend or endorse any specific hospital, clinician, "
        "or treatment."
    )


def show_hospital_navigation_section(categories: list[str]) -> None:
    """Show hospital list after category results (city dropdown + CSV filter)."""
    st.markdown("---")
    st.subheader("🏥 Hospital & service navigation")
    st.markdown(
        f"Based on your check-in (**{', '.join(categories)}**), "
        "you can browse sample hospitals below. "
        "Select a city to see matching services from our database."
    )

    hospitals = load_hospitals()

    if not hospitals:
        st.error("Could not find hospitals.csv. Please add the file to the project folder.")
        return

    selected_city = st.selectbox(
        "Select a city",
        ["— Choose a city —"] + MAJOR_CITY_OPTIONS,
        key="hospital_city_select",
    )

    if selected_city == "— Choose a city —":
        st.info("Choose one of **30 major cities** in China to see sample hospitals.")
        return

    show_hospital_disclaimer()

    matching = filter_hospitals_by_city(hospitals, selected_city)

    if not matching:
        st.warning(
            "No hospitals were found for this city. "
            "This is an early prototype—the hospital database is still being expanded."
        )
        return

    st.markdown(f"**{len(matching)}** hospital(s) in **{selected_city}**")

    for index, hospital in enumerate(matching):
        with st.container(border=True):
            show_hospital_card(hospital)

        if index < len(matching) - 1:
            st.markdown("<br>", unsafe_allow_html=True)


def render_footer() -> None:
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #666; font-size: 0.9rem;'>"
        "Prototype project for educational and research purposes only."
        "</p>",
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Mental Health Support",
        page_icon="🧠",
        layout="wide",
    )

    # Remember results after Analyze so the page does not reset when
    # the user changes the city dropdown (Streamlit reruns the whole app).
    if "analyzed" not in st.session_state:
        st.session_state.analyzed = False
        st.session_state.categories = []

    # --- Sidebar ---
    with st.sidebar:
        st.header("About this project")
        st.markdown(
            """
            This prototype explores how a simple web app might help people:

            - **Check in** on how they are feeling
            - **Spot broad themes** in their words (stress, sleep, mood, anxiety)
            - **See gentle, non-medical ideas** for next steps
            - **Think about support types** that could fit their situation

            It is part of a **mental health support and hospital navigation**
            research concept—not a replacement for professional care.
            """
        )
        st.divider()
        st.markdown("**How to use**")
        st.markdown(
            "1. Describe your feelings in the text box  \n"
            "2. Click **Analyze**  \n"
            "3. Review categories and hospital options by city"
        )

    # --- Main page ---
    st.title("🧠 Mental Health Support Prototype")
    st.caption("Emotional check-in · broad themes · gentle support ideas")

    show_disclaimer()

    st.markdown("---")

    st.subheader("How are you feeling?")
    st.markdown(
        "Share a few sentences in your own words. "
        "There are no right or wrong answers."
    )

    user_input = st.text_area(
        "Describe how you feel",
        placeholder="Example: I've been very stressed and not sleeping well...",
        height=140,
        label_visibility="collapsed",
    )

    analyze_clicked = st.button("🔍 Analyze", type="primary", use_container_width=False)

    if analyze_clicked:
        if not user_input.strip():
            st.session_state.analyzed = False
            st.session_state.categories = []
            st.warning("Please describe how you feel before analyzing.")
        else:
            st.session_state.analyzed = True
            st.session_state.categories = categorize_feelings(user_input)

    if st.session_state.analyzed:
        st.markdown("---")

        categories = st.session_state.categories

        st.subheader("📋 Your results")
        st.markdown(
            f"Based on your words, we noticed **{len(categories)}** broad theme(s). "
            "The cards below offer general ideas only—they do **not** diagnose any condition."
        )

        st.markdown("<br>", unsafe_allow_html=True)

        for index, category in enumerate(categories):
            with st.container(border=True):
                show_category_result(category)

            if index < len(categories) - 1:
                st.markdown("<br>", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown(
            "*If you are in crisis or need urgent help, "
            "contact local emergency services or a crisis helpline in your area.*"
        )

        show_hospital_navigation_section(categories)

    render_footer()


if __name__ == "__main__":
    main()
