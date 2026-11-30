
import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

FILES = [
    BASE_DIR / "input" / "sales" / "sales_january.csv",
    BASE_DIR / "input" / "sales" / "sales_february.csv",
    BASE_DIR / "input" / "purchases" / "purchases_january.csv",
    BASE_DIR / "input" / "purchases" / "purchases_february.csv",
    BASE_DIR / "input" / "stock" / "stock.csv",
]


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def verify_hash(file_path):

    print(f"\nFile: {file_path.name}")

    if not file_path.exists():
        print("STATUS: FAIL - File not found")
        return False

    first_hash = calculate_file_hash(file_path)
    second_hash = calculate_file_hash(file_path)

    print(f"First Hash : {first_hash}")
    print(f"Second Hash: {second_hash}")
    print(f"Hash Length: {len(first_hash)}")

    if first_hash == second_hash and len(first_hash) == 64:
        print("STATUS: PASS")
        return True

    print("STATUS: FAIL")
    return False


def main():

    print("=" * 55)
    print("SHA-256 VERIFICATION REPORT")
    print("=" * 55)

    passed = 0
    failed = 0

    for file_path in FILES:

        if verify_hash(file_path):
            passed += 1
        else:
            failed += 1

    print("\n" + "=" * 55)
    print("FINAL SUMMARY")
    print("=" * 55)

    print(f"Total Files : {len(FILES)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:
        print("\nALL FILES PASSED SHA-256 VERIFICATION")
    else:
        print("\nSOME FILES FAILED VERIFICATION")


if __name__ == "__main__":
    main()
