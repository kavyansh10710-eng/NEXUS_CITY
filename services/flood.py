def predict_flood(city):

    data = {

        "surat":"Medium",

        "navsari":"Low",

        "valsad":"Low",

        "ahmedabad":"Low"
    }

    return data.get(city.lower(),"Unknown")
