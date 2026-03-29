try:
    import api.main
    print("Success")
except Exception as e:
    import traceback
    with open("err.txt", "w", encoding="utf-8") as f:
        traceback.print_exc(file=f)
    print("Error saved to err.txt")
