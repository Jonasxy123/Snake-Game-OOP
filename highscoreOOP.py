import shelve

def save_highscore(hs: int) -> None:
    with shelve.open('highscore') as file:
        file['highscore'] = hs
    
def load_highscore() -> int:
    try:
        with shelve.open("highscore", flag="w") as file:
            print(file['highscore'])
            return file['highscore']
    except Exception:
        return 0

def reset_highscore() -> None: # resets the highscore to 0
    with shelve.open("highscore") as file:
        file['highscore'] = 0
