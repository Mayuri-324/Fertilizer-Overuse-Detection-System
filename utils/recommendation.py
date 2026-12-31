def get_recommendation(prediction, nitrogen, phosphorus, potassium):

    if prediction == 1:

        rec = []

        if nitrogen > 80:
            rec.append("Reduce Nitrogen.")

        if phosphorus > 60:
            rec.append("Reduce Phosphorus.")

        if potassium > 60:
            rec.append("Reduce Potassium.")

        rec.append("Use organic fertilizers.")
        rec.append("Perform soil testing.")

        return "Overuse detected. " + " ".join(rec)

    else:

        return "Fertilizer usage is optimal. Maintain current levels."