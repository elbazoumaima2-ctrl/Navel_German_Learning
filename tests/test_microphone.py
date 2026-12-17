import speech_recognition as sr

recognizer = sr.Recognizer()

try:
    with sr.Microphone(device_index=1) as source:

        print("Calibration du microphone...")
        recognizer.adjust_for_ambient_noise(source, duration=2)

        print("Sprich jetzt!")

        audio = recognizer.listen(
            source,
            timeout=10,
            phrase_time_limit=10
        )

    print("Reconnaissance en cours...")

    text = recognizer.recognize_google(
        audio,
        language="de-DE"
    )

    print("Texte reconnu :", text)

except sr.WaitTimeoutError:
    print("ERREUR : aucune parole détectée.")

except sr.UnknownValueError:
    print("ERREUR : parole non comprise.")

except sr.RequestError as error:
    print("ERREUR API :", error)

except Exception as error:
    print("ERREUR TECHNIQUE :", error)