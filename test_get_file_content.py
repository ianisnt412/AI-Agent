from functions.get_file_content import get_file_content
from config import CHARACTER_LIMIT

def main():
    result = get_file_content("calculator", "lorem.txt")
    print(len(result))
    if f"truncated at {CHARACTER_LIMIT} characters]" in result:
        print("The file was truncated")
    
    print(get_file_content("calculator", "main.py"))
    print(get_file_content("calculator", "pkg/calculator.py"))
    print(get_file_content("calculator", "/bin/cat"))
    print(get_file_content("calculator", "pkg/does_not_exist.py"))



if __name__ == "__main__":
    main()