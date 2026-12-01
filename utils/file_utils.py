import hashlib


def calculate_file_hash(file_bytes):
    """
    Generate a SHA-256 hash for file content.
    """

    sha256_hash = hashlib.sha256()

    sha256_hash.update(file_bytes)

    return sha256_hash.hexdigest()


def is_duplicate_file(file_bytes, upload_directory):
    """
    Check whether identical file content already exists.
    """

    new_file_hash = calculate_file_hash(file_bytes)

    for file_path in upload_directory.iterdir():

        if not file_path.is_file():
            continue

        existing_hash = calculate_file_hash(
            file_path.read_bytes()
        )

        if new_file_hash == existing_hash:
            return True, file_path.name

    return False, None
