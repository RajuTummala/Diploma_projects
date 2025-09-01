import mysql.connector
from tkinter import *
import tkinter as tk
from tkinter import ttk, messagebox
from googletrans import Translator, LANGUAGES
import speech_recognition as sr
import gtts
import noisereduce as nr
import numpy as np
from scipy.io.wavfile import write
from playsound import playsound
import os



# Initialize 
recognizer = sr.Recognizer()
translator = Translator()


# Define source and target language for translation
def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="TranslatorDB"
        )
        return conn
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", "Error connecting to database: ")
        return None
    

def reduce_noise(audio_data, sample_rate):
    """
    Reduce noise from the audio data using noisereduce.
    """
    # Use the first 0.5 seconds of audio as the noise profile
    noise_profile = audio_data[:int(0.5 * sample_rate)]
    # Reduce noise
    reduced_audio = nr.reduce_noise(y=audio_data, sr=sample_rate, y_noise=noise_profile)
    return reduced_audio

import time  # Import time to generate unique filenames

def listen_and_translate():
    global cleaned_audio_path, translated_audio_path 

    try:
        target_lang = choose_language.get()
        if target_lang == "Translate Language":
            messagebox.showerror("Error", "Please select a target language!")
            return

        # Display message and delay recognition
        messagebox.showinfo("Voice Input", "Speak now...")
        root.after(500, start_recognition)  # Delay recognition by 500ms

    except Exception as e:
        messagebox.showerror("Error", "An error occurred!")

def start_recognition():
    """Handles actual speech recognition."""
    global cleaned_audio_path, translated_audio_path 
    try:
        with sr.Microphone(sample_rate=44100) as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

            # Convert the audio to NumPy array
            audio_data = np.frombuffer(audio.get_raw_data(), dtype=np.int16)
            sample_rate = 44100
            cleaned_audio = reduce_noise(audio_data, sample_rate)

            # Generate unique filename using timestamp
            timestamp = int(time.time())
            cleaned_audio_path = f"cleaned_audio_{timestamp}.wav"
            write(cleaned_audio_path, sample_rate, cleaned_audio)

            # Convert speech to text and detect language
            text = recognizer.recognize_google(audio)
            detected_lang = translator.detect(text).lang  

            text_entry1.delete(1.0, "end")
            text_entry1.insert("end", text)

            translated_text = translator.translate(text, src=detected_lang, dest=lang_codes[target_lang]).text
            text_entry2.delete(1.0, "end")
            text_entry2.insert("end", translated_text)

            translated_audio_path = save_translated_audio(translated_text, target_lang, timestamp)

            # Store in database
            save_translation_to_db(text, translated_text, detected_lang, target_lang, cleaned_audio_path, translated_audio_path)

    except sr.UnknownValueError:
        messagebox.showerror("Error", "Could not understand the audio.")
    except sr.RequestError:
        messagebox.showerror("Error", "Speech recognition request failed.")
    except sr.WaitTimeoutError:
        messagebox.showerror("Error", "Listening timed out. Please speak again.")
    except Exception as e:
        messagebox.showerror("Error", "Network issues...")
    except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

def translate():
    lang_1 = text_entry1.get("1.0", "end-1c").strip()
    source_lang = select_language.get()
    target_lang = choose_language.get()
    
    if not lang_1.strip():
        messagebox.showerror("Language Translator", "Enter text to translate!")
        return
    if source_lang == "Select Language" or target_lang == "Select Language":
        messagebox.showerror("Language Translator", "Please select both source and target languages!")
        return

    text_entry2.delete(1.0, "end")
    translator = Translator()
    src_lang_code = lang_codes.get(source_lang)
    dest_lang_code = lang_codes.get(target_lang)
    
    if not src_lang_code or not dest_lang_code:
        messagebox.showerror("Error", "Invalid language selected!")
        return
    
    try:
        output = translator.translate(lang_1, src=src_lang_code, dest=dest_lang_code).text
        text_entry2.insert("end", output)

        timestamp = int(time.time())
        global translated_audio_path
        translated_audio_path = save_translated_audio(output, target_lang, timestamp)

    # Ensure the file is available before playing
        if os.path.exists(translated_audio_path):
            playsound(translated_audio_path) 


        # Save to database (no cleaned audio in this case)
        save_translation_to_db(lang_1, output, source_lang, target_lang, None, translated_audio_path)
    except Exception as e:
        messagebox.showerror("Error", f"Translation failed: {e}")
def save_translation_to_db(input_text, translated_text, source_lang, target_lang, cleaned_audio_path, translated_audio_path):
        
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM history")
            count = cursor.fetchone()[0] + 1
            
            cursor.execute("""
                INSERT INTO history (id, input_text, translated_text, source_language, target_language,cleaned_audio_path, translated_audio_path)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (count,input_text, translated_text, source_lang, target_lang, cleaned_audio_path, translated_audio_path))
            conn.commit()
            cursor.close()
            conn.close()
            load_history()
    
def load_history():
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, input_text, source_language, target_language FROM history ORDER BY id")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        history_dropdown["values"] = [f"{row[0]}. {row[1][:30]} ({row[2]} → {row[3]})" for row in rows] if rows else ["No History Available"]
        history_dropdown.current(0)

def show_selected_history(event):
    selected = history_dropdown.get()
    if not selected or "No History Available" in selected:
        return
    
    history_id = selected.split(".")[0].strip()
    conn = connect_db()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT input_text, translated_text, cleaned_audio_path, translated_audio_path FROM history WHERE id = %s", (history_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if row:
            text_entry1.delete(1.0, "end")
            text_entry1.insert("end", row[0])
            text_entry2.delete(1.0, "end")
            text_entry2.insert("end", row[1])

            global cleaned_audio_path, translated_audio_path
            cleaned_audio_path = row[2]
            translated_audio_path = row[3]

def play_cleaned_audio():
    global cleaned_audio_path
    if cleaned_audio_path and os.path.exists(cleaned_audio_path):
        playsound(cleaned_audio_path)
    else:
        messagebox.showerror("Error", "No cleaned audio available!")

def play_translated_audio():
    global translated_audio_path
    if translated_audio_path and os.path.exists(translated_audio_path):
        playsound(translated_audio_path)
    else:
        messagebox.showerror("Error", "No translated audio available!")

def save_translated_audio(text, lang, timestamp):
    translated_audio_path = f"translated_speech_{timestamp}.mp3"
    tts = gtts.gTTS(text, lang=lang_codes[lang])
    tts.save(translated_audio_path)
    return translated_audio_path  # Ensure this filename is returned


def play_translated_audio():
    global translated_audio_path
    if translated_audio_path and os.path.exists(translated_audio_path):
        playsound(translated_audio_path)
    else:
        messagebox.showerror("Error", "No translated audio available!")


def delete_selected_history():
    selected = history_dropdown.get()
    if not selected or "No History Available" in selected:
        return
    
    history_id = selected.split(".")[0].strip()
    response = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete history ID {history_id}?")
    if response:
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM history WHERE id = %s", (history_id,))
            conn.commit()
            cursor.close()
            
            cursor = conn.cursor()
            cursor.execute("SET @num := 0;")
            cursor.execute("UPDATE history SET id = @num := @num + 1 ORDER BY id;")
            conn.commit()
            cursor.close()
            conn.close()
            messagebox.showinfo("Success", "Selected history entry deleted!")
            
            text_entry1.delete(1.0, "end")
            text_entry2.delete(1.0, "end")
            load_history()

def clear_history():
    response = messagebox.askyesno("Confirm Deletion", "Are you sure you want to clear all history?")
    if response:
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM history")
            conn.commit()
            cursor.close()
            conn.close()
            messagebox.showinfo("Success", "All history cleared!")
            
            text_entry1.delete(1.0, "end")
            text_entry2.delete(1.0, "end")
            load_history()

def clear():
    text_entry1.delete(1.0, "end")
    text_entry2.delete(1.0, "end")

def swap_languages():
    # Get current selections
    source_lang = select_language.get()
    target_lang = choose_language.get()

    if source_lang == "Select Language" or target_lang == "Translate Language":
        messagebox.showerror("Error", "Please select both source and target languages!")
        return

    # Swap the selections
    select_language.set(target_lang)
    choose_language.set(source_lang)

    # Swap the text
    text1 = text_entry1.get("1.0", "end-1c")
    text2 = text_entry2.get("1.0", "end-1c")
    
    text_entry1.delete("1.0", "end")
    text_entry1.insert("end", text2)

    text_entry2.delete("1.0", "end")
    text_entry2.insert("end", text1)

root = tk.Tk()
root.title("Language Translator")
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
root.geometry(f"{screen_width}x{screen_height}")

lang_codes = {name.title(): code for code, name in LANGUAGES.items()}

Label(root, text="Language Translator", font=("Helvetica", 20, "bold")).pack(pady=20)

frame = Frame(root)
frame.pack()

select_language = ttk.Combobox(frame, width=30, state="readonly", font=("verdana", 12))
select_language["values"] = ["Select Language"] + list(lang_codes.keys())
select_language.grid(row=0, column=0, padx=10)
select_language.current(0)

choose_language = ttk.Combobox(frame, width=30, state="readonly", font=("verdana", 12))
choose_language["values"] = ["Translate Language"] + list(lang_codes.keys())
choose_language.grid(row=0, column=1, padx=10)
choose_language.current(0)

history_dropdown = ttk.Combobox(frame, width=40, state="readonly", font=("verdana", 12))
history_dropdown.grid(row=0, column=2, padx=10)
history_dropdown.bind("<<ComboboxSelected>>", show_selected_history)
load_history()

text_entry1 = Text(root, width=40, height=10, font=("verdana", 12))
text_entry1.pack(pady=10)
mic_button1 = Button(root, text="🎤", command=listen_and_translate, font=("verdana", 12, "bold"))
mic_button1.pack()

text_entry2 = Text(root, width=40, height=10, font=("verdana", 12))
text_entry2.pack(pady=10)
    
btn_frame = Frame(root)
btn_frame.pack()

Button(btn_frame, text="Translate", command=translate, font=("verdana", 12, "bold"), bg="#248aa2", fg="white").grid(row=0, column=0, padx=10)
Button(btn_frame, text="Clear", command=clear, font=("verdana", 12, "bold"), bg="#248aa2", fg="white").grid(row=0, column=1, padx=10)
Button(btn_frame, text="Delete Selected", command=delete_selected_history, font=("verdana", 12, "bold"), bg="red", fg="white").grid(row=0, column=2, padx=10)
Button(btn_frame, text="Clear History", command=clear_history, font=("verdana", 12, "bold"), bg="darkred", fg="white").grid(row=0, column=3, padx=10)
Button(btn_frame, text="🔄 Swap Languages", command=swap_languages, font=("verdana", 12, "bold"), bg="#f4a261", fg="white").grid(row=0, column=4, padx=10)
Button(root, text="🔊 Play Cleaned Audio", command=play_cleaned_audio).pack()
Button(root, text="🔊 Play Translated Audio", command=play_translated_audio).pack()
root.mainloop()