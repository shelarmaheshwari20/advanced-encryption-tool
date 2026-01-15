import os
import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import base64

def generate_key(password, salt):
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    return kdf.derive(password.encode())

def encrypt_file():
    file_path = filedialog.askopenfilename()
    password = password_entry.get()

    if not file_path or not password:
        messagebox.showerror("Error", "Select file and enter password")
        return

    with open(file_path, 'rb') as f:
        data = f.read()

    salt = os.urandom(16)
    iv = os.urandom(16)
    key = generate_key(password, salt)
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(data) + padder.finalize()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()

    with open(file_path + ".enc", 'wb') as f:
        f.write(salt + iv + encrypted)

    messagebox.showinfo("Success", "File Encrypted Successfully")

def decrypt_file():
    file_path = filedialog.askopenfilename()
    password = password_entry.get()

    if not file_path or not password:
        messagebox.showerror("Error", "Select file and enter password")
        return

    with open(file_path, 'rb') as f:
        salt = f.read(16)
        iv = f.read(16)
        encrypted_data = f.read()

    key = generate_key(password, salt)

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    decrypted_padded = decryptor.update(encrypted_data) + decryptor.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    decrypted = unpadder.update(decrypted_padded) + unpadder.finalize()
    output_file = file_path.replace(".enc", "_decrypted")
    with open(output_file, 'wb') as f:
        f.write(decrypted)

    messagebox.showinfo("Success", "File Decrypted Successfully")

# GUI
app = tk.Tk()
app.title("Advanced Encryption Tool - AES 256")
app.geometry("400x300")

tk.Label(app, text="AES-256 Encryption Tool", font=("Arial", 16)).pack(pady=10)

tk.Label(app, text="Enter Password").pack()
password_entry = tk.Entry(app, show="*", width=30)
password_entry.pack(pady=5)

tk.Button(app, text="Encrypt File", command=encrypt_file, width=20).pack(pady=10)
tk.Button(app, text="Decrypt File", command=decrypt_file, width=20).pack(pady=5)

app.mainloop()