from flask import Flask, jsonify, make_response, request
import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import subprocess

app = Flask(__name__)

WEBSITE_URLS = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "whatsapp": "https://web.whatsapp.com",
    "github": "https://github.com",
    "gmail": "https://mail.google.com",
}

WEBSITE_NAMES = {
    "google": "Google",
    "youtube": "YouTube",
    "instagram": "Instagram",
    "facebook": "Facebook",
    "whatsapp": "WhatsApp",
    "github": "GitHub",
    "gmail": "Gmail",
}

engine = pyttsx3.init()

voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)
engine.setProperty('rate',170)


def speak(audio):
    engine.say(audio)
    engine.runAndWait()


def wish():

    hour = datetime.datetime.now().hour

    if hour <12:
        speak("Good Morning")

    elif hour <18:
        speak("Good Afternoon")

    else:
        speak("Good Evening")


def take_command():

    r = sr.Recognizer()

    with sr.Microphone() as source:

        print("Listening...")

        r.pause_threshold = 1

        audio = r.listen(source)

    try:

        print("Recognizing...")

        query = r.recognize_google(audio,language='en-in')

        print(query)

    except Exception:

        return "none"

    return query.lower()


def json_response(payload, status=200):
    response = make_response(jsonify(payload), status)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def run_desktop_app(command):
    try:
        subprocess.Popen(command, shell=True)
        return True
    except Exception as exc:
        print(f"Could not open app: {exc}")
        return False


def make_website_action(site):
    words = site.strip().lower().split()
    clean_site = " ".join(word for word in words if word not in {"website", "app"}).strip()

    if not clean_site:
        return None

    url = WEBSITE_URLS.get(clean_site)

    if not url:
        domain = clean_site.replace(" ", "")
        if "." not in domain:
            domain = f"{domain}.com"
        url = f"https://www.{domain}"

    display_name = WEBSITE_NAMES.get(clean_site, clean_site.title())
    return {
        "response": f"Opening {display_name}",
        "action": {"type": "open_url", "url": url}
    }


@app.route('/listen', methods=["GET", "OPTIONS"])

def listen():
    if request.method == "OPTIONS":
        return json_response({})

    query = take_command()
    response_text = query
    action = None

    if query == "none":
        return json_response({
            "response": "I could not hear that clearly. Please try again.",
            "query": "",
            "status": "error"
        })


    if "open google" in query:

        website = make_website_action("google")
        response_text = website["response"]
        action = website["action"]


    elif "open youtube" in query:

        website = make_website_action("youtube")
        response_text = website["response"]
        action = website["action"]


    elif "time" in query:

        time = datetime.datetime.now().strftime("%H:%M")

        speak(f"The time is {time}")
        response_text = f"The time is {time}"


    elif "date" in query:

        date = datetime.datetime.now().strftime("%d %B %Y")

        speak(date)
        response_text = date


    elif "wikipedia" in query:

        query=query.replace("wikipedia","")

        try:
            result=wikipedia.summary(query,sentences=2)
        except Exception:
            result = "I could not find that on Wikipedia."

        speak(result)
        response_text = result


    elif "open notepad" in query:

        opened = run_desktop_app("notepad")
        response_text = "Opening Notepad" if opened else "I could not open Notepad"
        speak(response_text)


    elif "calculator" in query:

        opened = run_desktop_app("calc")
        response_text = "Opening Calculator" if opened else "I could not open Calculator"
        speak(response_text)


    elif query.startswith("open "):

        site = query.replace("open ", "", 1).strip()

        if site:
            website = make_website_action(site)
            response_text = website["response"]
            action = website["action"]


    elif "exit" in query:

        speak("Goodbye")

        return json_response({"response":"Goodbye", "query": query, "status": "ok"})


    return json_response({
        "response": response_text,
        "query": query,
        "action": action,
        "status": "ok"
    })


if __name__=="__main__":

    wish()

    app.run(debug=True)
