from utils.file_utils import (
    calculate_file_hash,
    is_duplicate_file
)


def test_file_hash():

    content = b"Hello DocuMind"

    hash_one = calculate_file_hash(content)
    hash_two = calculate_file_hash(content)

    assert hash_one == hash_two

    print("File hash test passed!")


def test_duplicate_detection(tmp_path):

    existing_file = tmp_path / "document.pdf"

    existing_file.write_bytes(b"Sample PDF content")

    duplicate_content = b"Sample PDF content"

    is_duplicate, filename = is_duplicate_file(
        duplicate_content,
        tmp_path
    )

    assert is_duplicate is True
    assert filename == "document.pdf"

    print("Duplicate detection test passed!")


def test_unique_file(tmp_path):

    existing_file = tmp_path / "document.pdf"

    existing_file.write_bytes(b"Original content")

    new_content = b"Different content"

    is_duplicate, filename = is_duplicate_file(
        new_content,
        tmp_path
    )

    assert is_duplicate is False
    assert filename is None

    print("Unique file test passed!")


if __name__ == "__main__":

    test_file_hash()
    test_duplicate_detection()
    test_unique_file()

    print("\nAll file utility tests passed!")