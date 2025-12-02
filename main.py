from ATFXParser import ATFXParser

PATH = 'SIG0002.atfx'

def main():
    parser = ATFXParser(PATH)
    model = parser.parse()
    print(model.signals[40].get_data())

    return

main()