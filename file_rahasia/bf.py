import zipfile
import sys

def crack_zip(zip_file, wordlist_file):
    try:
        zf = zipfile.ZipFile(zip_file)
    except FileNotFoundError:
        print(f"File ZIP tidak ditemukan: {zip_file}")
        return

    try:
        with open(wordlist_file, 'r', encoding='utf-8', errors='ignore') as f:
            passwords = f.readlines()
    except FileNotFoundError:
        print(f"Wordlist tidak ditemukan: {wordlist_file}")
        return

    total = len(passwords)
    print(f"Mencoba {total} password...\n")

    for i, password in enumerate(passwords, 1):
        password = password.strip()
        try:
            zf.extractall(pwd=password.encode('utf-8'))
            print(f"✅ Password ditemukan: {password}")
            print(f"   (Percobaan ke-{i} dari {total})")
            return
        except:
            print(f"[{i}/{total}] Salah: {password}", end='\r')

    print("\n❌ Password tidak ditemukan dalam wordlist.")

if __name__ == "__main__":
    zip_file   = "File_Rahasiah.zip"
    wordlist   = "wordlist.txt"
    crack_zip(zip_file, wordlist)