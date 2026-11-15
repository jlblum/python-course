import tkinter as tk
from PIL import Image, ImageTk
import io
#import urllib.request
import requests
from html.parser import HTMLParser
import feedparser

URL_TO_COMIC = "https://xkcd.com/rss.xml"
# This might as well be a global variable

class ComicImageParser(HTMLParser):
    """This class handles parsing the HTML retrieved. We want to get the image and caption 
       into our class attributes."""
    def __init__(self):
        """Constructor"""
        super().__init__()
        self.img_src = None
        self.caption_text = ""

    def handle_starttag(self, tag, attrs):
        """Get the image and text from dictionary"""
        if tag == "img" and self.img_src is None:
            attr_dict = dict(attrs)
            self.img_src = attr_dict.get("src")
            self.caption_text = attr_dict.get("title") or attr_dict.get("alt", "")


class reader:
    def __init__(self,root,URL):
        """Building the GUI"""
        self.root=root
        self.root.title("CSCI3025 Webcomic Reader - Blum, J.")
        self.root.geometry("800x600")

        self.media = []
        self.currentDoc = 0
        self.photo_ref = None  #Have used this technique in previous assignment to keep a reference to the data

        # UI Layout here
        self.title_label = tk.Label(root, text="Loading feed...", font=("Arial", 16, "bold"), pady=10)
        self.title_label.pack()

        self.image_label = tk.Label(root)
        self.image_label.pack(pady=5)

        self.caption_label = tk.Label(root, text="", font=("Arial", 10), wraplength=600, justify="left")
        self.caption_label.pack(pady=(0, 8))

        # Buttons
        btn_frame = tk.Frame(root, pady=10)
        btn_frame.pack()

        self.prev_btn = tk.Button(btn_frame, text="← Newer", command=self.show_newer, width=12)
        self.prev_btn.pack(side="left", padx=10)

        self.next_btn = tk.Button(btn_frame, text="Older →", command=self.show_older, width=12)
        self.next_btn.pack(side="left", padx=10)

        self.root.after(100, lambda: self.load_feed(URL_TO_COMIC))

    def load_feed(self, feed_url):
            """This method makes use of the feedparser library, to parse the rss/json"""
            try:
                feed = feedparser.parse(feed_url)
                if not feed.entries:
                    self.title_label.config(text="Failed to load feed")
                    return

                for entry in feed.entries:
                    parser = ComicImageParser()
                    parser.feed(entry.get("description", "") or entry.get("summary", ""))

                    img_src = parser.img_src
                    if not img_src:
                        continue

                    self.media.append({
                        "title": entry.get("title", "Untitled"),
                        "img_url": img_src,
                        "caption": parser.caption_text or "",})

                if self.media:
                    self.display_content(0)
                else:
                    self.title_label.config(text="No comics found in feed")

            except Exception as e:
                 self.title_label.config(text=f"Error loading feed: {e}")        


    def display_content(self, index):
            """This method makes use of the PIL library to get images into the GUI. Also handles the Caption text."""
            if not (0 <= index < len(self.media)):
                return

            self.currentDoc = index          # ← important
            comic = self.media[index]

            self.title_label.config(text=f"{comic['title']} ({index + 1}/{len(self.media)})")
            self.caption_label.config(text=comic["caption"])

            try:
                response = requests.get(comic["img_url"],headers={"User-Agent": "Mozilla/5.0"})
                response.raise_for_status()
                img_data=response.content

                pil_image = Image.open(io.BytesIO(img_data))
                pil_image.thumbnail((600, 380), Image.Resampling.LANCZOS)

                self.photo_ref = ImageTk.PhotoImage(pil_image)
                self.image_label.config(image=self.photo_ref)


            except requests.exceptions.HTTPError as err:    # use the exception errors provided with requests library
                #print (f"HTTP error - something went wrong! : {err}")
                self.image_label.config(image="", text=f"Failed to load image:\n{e}\nProbable HTTP error!")
                self.photo_ref = None
            
            except requests.exceptions.RequestException as err: # as stated above, when the error is not an HTTPError
                self.image_label.config(image="", text=f"Failed to load image:\n{e}\nSome sort of error occured!")
                self.photo_ref = None
        
        # Button states
            self.prev_btn.config(state="normal" if index > 0 else "disabled")
            self.next_btn.config(state="normal" if index < len(self.media) - 1 else "disabled")    
    
    def show_newer(self):
         """Provides function for the newer comic button"""
         if self.currentDoc > 0:
             self.display_content(self.currentDoc - 1)

    def show_older(self):
        """Provides function the the older comic button"""
        if self.currentDoc < len(self.media) - 1:
            self.display_content(self.currentDoc + 1)

"""Instantiate app"""
if __name__ == "__main__":
    root = tk.Tk()
    app = reader(root, URL_TO_COMIC)
    root.mainloop()