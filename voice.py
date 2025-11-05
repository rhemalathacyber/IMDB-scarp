import speech_recognition as sr
import pandas as pd
import os

CSV_FILE = "movie_data/imdb_top250.csv"

def listen_voice():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Speak the movie name (Tamil or English)...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
    try:
        text = recognizer.recognize_google(audio, language="en-US")
        print(f"🗣️ You said: {text}")
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand audio")
        return None
    except sr.RequestError as e:
        print(f"❌ Could not request results; {e}")
        return None

def search_movie_csv(movie_name):
    if not os.path.exists(CSV_FILE):
        print("❌ CSV file not found. Run the scraper first.")
        return
    df = pd.read_csv(CSV_FILE)
    found = df[df['title'].str.lower().str.contains(movie_name.lower())]
    if not found.empty:
        movie = found.iloc[0]
        print(f"✅ Found: {movie['title']}\n🔗 {movie['url']}")
    else:
        print("❌ Movie not found in Top 250 list.")

def main():
    while True:
        choice = input("👉 Type '1' for Voice Input or '2' to Type Movie Name: ").strip()
        if choice == "1":
            movie_name = listen_voice()
            if movie_name:
                search_movie_csv(movie_name)
        elif choice == "2":
            movie_name = input("🎬 Enter movie name: ").strip()
            search_movie_csv(movie_name)
        elif choice.lower() == "exit":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Try again.")

if __name__ == "__main__":
    main()
