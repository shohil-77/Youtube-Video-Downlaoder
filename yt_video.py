import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import yt_dlp

# --- Premium Theme Colors ---
BG_COLOR = '#212121'  # Dark Grey background
FG_COLOR = '#EEEEEE'  # Off White text
ACCENT_COLOR = '#4CAF50'  # Green accent
ENTRY_BG = '#333333'  # Dark grey for inputs
STATUS_SUCCESS = '#8BC34A'  # Light Green
STATUS_ERROR = '#EF5350'  # Red


def browse_folder():
  folder_selected = filedialog.askdirectory()
  if folder_selected:
    path_entry.delete(0, tk.END)
    path_entry.insert(0, folder_selected)


def download_video():
  url = entry_url.get().strip()
  selected_option = quality_combobox.get()
  save_path = path_entry.get().strip()

  if not url:
    messagebox.showerror('Error', 'Bhai pehle YouTube video ka URL toh daal!')
    return

  if not save_path or not os.path.exists(save_path):
    messagebox.showerror('Error', 'Bhai koi valid save folder select karo!')
    return

  out_template = os.path.join(save_path, '%(title)s.%(ext)s')

  # Check karein ki user ne MP3 select kiya hai ya Video
  if 'MP3' in selected_option:
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',  # Best audio bitrate
            }
        ],
        'outtmpl': out_template,
    }
  else:
    quality_map = {
        '4K (2160p)': 2160,
        '2K (1440p)': 1440,
        '1080p Full HD': 1080,
        '720p HD': 720,
        'Best Available': None,
    }

    max_height = quality_map.get(selected_option)

    if max_height:
      ydl_format = (
          f'bestvideo[height<={max_height}]+bestaudio/best[height<={max_height}]'
      )
    else:
      ydl_format = 'best'

    ydl_opts = {
        'format': ydl_format,
        'merge_output_format': 'mp4',
        'outtmpl': out_template,
    }

  status_label.config(
      text='Downloading... Please wait ⏳', fg=FG_COLOR, font=('Segoe UI', 10)
  )
  download_btn.config(state=tk.DISABLED)

  def run_download():
    try:
      with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)

        if 'MP3' in selected_option:
          final_file = os.path.splitext(filename)[0] + '.mp3'
        else:
          final_file = os.path.splitext(filename)[0] + '.mp4'

      root.after(
          0,
          lambda: status_label.config(
              text='Download Complete! 🎉',
              fg=STATUS_SUCCESS,
              font=('Segoe UI', 10, 'bold'),
          ),
      )
      root.after(
          0,
          lambda: messagebox.showinfo(
              'Success', f'Successfully download ho gaya!\n\nSaved at:\n{final_file}'
          ),
      )
    except Exception as e:
      root.after(
          0,
          lambda: status_label.config(
              text='Download Failed ❌',
              fg=STATUS_ERROR,
              font=('Segoe UI', 10, 'bold'),
          ),
      )
      root.after(
          0,
          lambda: messagebox.showerror('Error', f'Kuch error aa gaya:\n{e}'),
      )
    finally:
      root.after(0, lambda: download_btn.config(state=tk.NORMAL))

  threading.Thread(target=run_download).start()


# --- UI WINDOW DESIGN ---
root = tk.Tk()
root.title('YouTube Pro Downloader')
root.geometry('520x550')
root.resizable(False, False)
root.configure(background=BG_COLOR)

style = ttk.Style()
style.theme_use('clam')

FONT_MAIN = ('Segoe UI', 11)
FONT_HEADER = ('Segoe UI', 18, 'bold')
FONT_LABEL = ('Segoe UI', 10, 'bold')

style.configure('TLabel', background=BG_COLOR, foreground=FG_COLOR, font=FONT_MAIN)
style.configure(
    'Header.TLabel',
    background=BG_COLOR,
    foreground=ACCENT_COLOR,
    font=FONT_HEADER,
)
style.configure(
    'Bold.TLabel', background=BG_COLOR, foreground=FG_COLOR, font=FONT_LABEL
)

header_label = ttk.Label(
    root, text='YouTube 4K & MP3 Downloader', style='Header.TLabel'
)
header_label.pack(pady=15)

# URL Field
url_label = ttk.Label(root, text='Paste YouTube Video URL:', style='Bold.TLabel')
url_label.pack(anchor='w', padx=40)

entry_url = tk.Entry(
    root,
    font=('Segoe UI', 11),
    bg=ENTRY_BG,
    fg=FG_COLOR,
    insertbackground='white',
    relief='flat',
)
entry_url.pack(fill='x', padx=40, ipady=6, pady=5)

# Save Location Section
path_label = ttk.Label(root, text='Save Location (Folder):', style='Bold.TLabel')
path_label.pack(anchor='w', padx=40, pady=(10, 0))

frame_path = tk.Frame(root, bg=BG_COLOR)
frame_path.pack(fill='x', padx=40, pady=5)

path_entry = tk.Entry(
    frame_path,
    font=('Segoe UI', 10),
    bg=ENTRY_BG,
    fg=FG_COLOR,
    insertbackground='white',
    relief='flat',
)
default_downloads = os.path.join(os.path.expanduser('~'), 'Downloads')
path_entry.insert(0, default_downloads)
path_entry.pack(side=tk.LEFT, fill='x', expand=True, ipady=6)

browse_btn = tk.Button(
    frame_path,
    text='Browse',
    command=browse_folder,
    bg='#555555',
    fg='white',
    font=('Segoe UI', 9, 'bold'),
    relief='flat',
    cursor='hand2',
)
browse_btn.pack(side=tk.RIGHT, padx=(5, 0), ipadx=10, ipady=4)

# Quality / Format Selection Dropdown
quality_label = ttk.Label(
    root, text='Select Quality / Format:', style='Bold.TLabel'
)
quality_label.pack(anchor='w', padx=40, pady=(10, 0))

qualities = [
    '4K (2160p)',
    '2K (1440p)',
    '1080p Full HD',
    '720p HD',
    'Best Available',
    '🎵 MP3 Audio (High Quality 320kbps)',
]
quality_combobox = ttk.Combobox(
    root, values=qualities, state='readonly', font=('Segoe UI', 11)
)
quality_combobox.pack(fill='x', padx=40, ipady=4, pady=5)
quality_combobox.set('4K (2160p)')

download_btn = tk.Button(
    root,
    text='Download',
    command=download_video,
    bg=ACCENT_COLOR,
    fg='white',
    font=('Segoe UI', 11, 'bold'),
    relief='flat',
    cursor='hand2',
)
download_btn.pack(fill='x', padx=40, ipady=8, pady=20)

status_label = tk.Label(root, text='', background=BG_COLOR, font=('Segoe UI', 10))
status_label.pack()

root.mainloop()