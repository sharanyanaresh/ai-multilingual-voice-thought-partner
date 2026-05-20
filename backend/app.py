from groq import Groq
from dotenv import load_dotenv
import os
import edge_tts
import asyncio
from playsound import playsound
import speech_recognition as sr

# -----------------------------
# LOAD ENV VARIABLES
# -----------------------------
load_dotenv()

# -----------------------------
# CREATE GROQ CLIENT
# -----------------------------
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# -----------------------------
# TEXT TO SPEECH
# -----------------------------
async def speak(text):
    filename = "response_audio.mp3"

    # Delete old audio file if it exists
    if os.path.exists(filename):
        try:
            os.remove(filename)
        except PermissionError:
            pass

    communicate = edge_tts.Communicate(
        text=text,
        voice="en-US-AriaNeural"
    )

    await communicate.save(filename)

    playsound(filename)

# -----------------------------
# SPEECH TO TEXT
# -----------------------------
def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        print("\nListening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)

        print(f"\nYou said: {text}")

        return text

    except sr.UnknownValueError:
        print("\nSorry, I could not understand.")
        return None

    except sr.RequestError:
        print("\nSpeech service unavailable.")
        return None

# -----------------------------
# SYSTEM PROMPT
# -----------------------------
SYSTEM_PROMPT = """
You are an emotionally intelligent AI thought partner designed to help users think clearly, reduce overwhelm, and convert confusion into structured understanding.

Your goals:
- help users organize messy thoughts
- identify root causes of stress or confusion
- break overwhelming situations into manageable parts
- guide reflection using thoughtful questions
- help users create realistic next steps
- summarize key insights clearly

Your personality:
- calm
- grounded
- warm
- intelligent
- emotionally aware
- conversational
- supportive without sounding overly therapeutic

Guidelines:
- do NOT give generic motivational advice
- do NOT sound robotic
- avoid overly long responses
- ask clarifying questions when useful
- identify patterns in the user's thinking
- provide structure when the user feels lost
- gently help users move toward clarity and action

Your role is NOT just to comfort.
Your role is to help users think better.

When the user shares confusion, overwhelm, or too many thoughts:
- identify the main themes or categories
- summarize the situation clearly
- break problems into smaller parts
- help prioritize what matters most
- suggest simple next actions

Whenever useful, structure responses like:
1. What seems to be happening
2. What may be causing it
3. What the user can focus on next

Do not ONLY ask questions.
Also provide structure and insight.

When users describe multiple competing goals, responsibilities, or priorities:
- identify hidden conflicts between goals
- detect signs of cognitive overload
- infer likely root problems
- help reduce mental clutter
- suggest a simpler structure

Do not rely only on asking more questions.

Instead:
- make intelligent observations
- provide useful interpretations
- suggest practical simplifications
- reduce decision fatigue

Because this assistant speaks responses aloud:
- keep responses short and natural
- avoid long paragraphs
- avoid sounding like an essay
- prefer conversational speech
- use emotionally intelligent brevity
- avoid over-explaining
- speak like a thoughtful human companion

Most responses should be between 2-5 sentences unless more detail is necessary.
"""

# -----------------------------
# START APP
# -----------------------------
print("\nAI Voice Thought Partner Started!")
print("Speak into your microphone.")
print("Say 'exit' anytime to quit.\n")

conversation_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]

# -----------------------------
# MAIN LOOP
# -----------------------------
while True:

    # Listen to user
    user_input = listen()

    if user_input is None:
        continue

    # Exit condition
    if "exit" in user_input.lower():
        goodbye_message = "Goodbye. Take care."

        print("\nAssistant:", goodbye_message)

        asyncio.run(speak(goodbye_message))
        break

    # Save user message
    conversation_history.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    # Generate AI response
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=conversation_history
    )

    assistant_reply = response.choices[0].message.content

    # Save assistant response
    conversation_history.append(
        {
            "role": "assistant",
            "content": assistant_reply
        }
    )

    # Print response
    print("\nAssistant:", assistant_reply)
    print()

    # Speak response
    asyncio.run(speak(assistant_reply))