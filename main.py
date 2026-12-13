import argparse

from air_strings.app import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--background", help="image for the custom background")
    run(background_path=parser.parse_args().background)
