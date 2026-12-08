from deepface import DeepFace
import numpy as np
import cv2

# আগের face embedding RAM-এ থাকবে
last_embedding = None

# Cosine similarity threshold
THRESHOLD = 0.65


def cosine_similarity(v1, v2):
    v1 = np.array(v1)
    v2 = np.array(v2)

    return np.dot(v1, v2) / (
        np.linalg.norm(v1) * np.linalg.norm(v2)
    )


def get_embedding(frame):

    try:

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = DeepFace.represent(
            img_path=rgb,
            model_name="Facenet512",
            detector_backend="yunet",
            enforce_detection=False
        )

        return result[0]["embedding"]

    except Exception as e:

        print("Face Error :", e)
        return None


def face_changed(frame):

    global last_embedding

    embedding = get_embedding(frame)

    if embedding is None:
        return False

    # First Face
    if last_embedding is None:

        last_embedding = embedding
        return True

    similarity = cosine_similarity(
        last_embedding,
        embedding
    )

    print(f"Similarity : {similarity:.3f}")

    # Different Person
    if similarity < THRESHOLD:

        last_embedding = embedding
        return True

    return False