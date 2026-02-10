import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
from pdf2image import convert_from_path
import pytesseract
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

# Set Tesseract path if required
# Uncomment and set this path if needed
# pytesseract.pytesseract.tesseract_cmd = r'D:\Program Files\Tesseract-OCR\tesseract.exe'


# Dynamically set the Tesseract path
if getattr(sys, 'frozen', False):  # Check if the script is running as a bundled executable
    tesseract_path = os.path.join(sys._MEIPASS, "Tesseract-OCR", "tesseract.exe")
else:
    tesseract_path = os.path.join(os.getcwd(), "Tesseract-OCR", "tesseract.exe")

pytesseract.pytesseract.tesseract_cmd = tesseract_path

# Set Tesseract path to the bundled folder
pytesseract.pytesseract.tesseract_cmd = os.path.join(os.getcwd(), "Tesseract-OCR", "tesseract.exe")
print("Tesseract Command Path:", pytesseract.pytesseract.tesseract_cmd)


def process_page(image, page_number, lang="eng+fas"):
    """
    Perform OCR on a single page.

    Args:
        image (PIL.Image): Image of the page.
        page_number (int): Page number for ordering.
        lang (str): Language for OCR.

    Returns:
        tuple: (page_number, extracted_text)
    """
    try:
        text = pytesseract.image_to_string(image, lang=lang)
        return page_number, text
    except Exception as e:
        return page_number, f"Error processing page {page_number}: {e}"


def process_files(file_paths, lang="eng+fas"):
    """
    Perform OCR on multiple files and return a single merged string.

    Args:
        file_paths (list): List of file paths.
        lang (str): Language for OCR.

    Returns:
        str: Combined text from all files.
    """
    combined_text = ""
    for file_path in file_paths:
        try:
            if file_path.lower().endswith('.pdf'):
                images = convert_from_path(file_path, dpi=300)
                results = []
                with ThreadPoolExecutor() as executor:
                    futures = {executor.submit(process_page, image, i + 1, lang): i for i, image in enumerate(images)}
                    for future in as_completed(futures):
                        page_number, text = future.result()
                        results.append((page_number, text))
                # Sort results by page number
                results.sort(key=lambda x: x[0])
                # Combine text in order
                for page_number, text in results:
                    combined_text += f"\n--- Page {page_number} ---\n{text}\n"
            elif file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG')):
                image = Image.open(file_path)
                text = pytesseract.image_to_string(image, lang=lang)
                combined_text += f"\n--- Image: {file_path} ---\n{text}\n"
            else:
                combined_text += f"\n--- File: {file_path} ---\nUnsupported file type.\n"
        except Exception as e:
            combined_text += f"\n--- File: {file_path} ---\nError processing file: {e}\n"
    return combined_text


def browse_files():
    file_paths = filedialog.askopenfilenames(filetypes=[("Image and PDF files", "*.png;*.jpg;*.jpeg;*.pdf")])
    if file_paths:
        results = process_files(file_paths)
        save_results(results, file_paths[0])  # Pass only the first file's path


def save_results(results, first_file_path):
    """
    Save OCR results automatically in the same directory as the first file.

    Args:
        results (str): Combined OCR text.
        first_file_path (str): Path of the first file processed.
    """
    try:
        # Get the directory and filename of the first file
        directory, filename = os.path.split(first_file_path)
        base_name, _ = os.path.splitext(filename)

        # Ensure the directory exists
        if not os.path.exists(directory):
            os.makedirs(directory)

        # Create the new filename with "_ocr" added
        output_filename = f"{base_name}_ocr.txt"
        output_path = os.path.join(directory, output_filename)

        # Save the results to the output path
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(results)
        messagebox.showinfo("Success", f"OCR results saved to {output_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save results: {e}")


def create_ui():
    root = tk.Tk()
    root.title("OCR Application")
    root.geometry("400x200")

    # Add buttons
    browse_button = tk.Button(root, text="Upload Images/PDFs", command=browse_files, width=20, height=2)
    browse_button.pack(pady=40)

    exit_button = tk.Button(root, text="Exit", command=root.quit, width=10, height=1)
    exit_button.pack()

    root.mainloop()


if __name__ == "__main__":
    create_ui()
