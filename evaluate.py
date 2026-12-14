from ask import answer

questions = [
    "What does the diagnostic LED pattern of three rapid red flashes followed by two solid amber flashes indicate on the X9 flight controller?",
    "Can the AeroVantage X9 be used for underwater sonar mapping at a depth of 50 metres?",
    "At what minimum per-cell voltage, in volts, does the X9 trigger a forced emergency Return-to-Home (RTH) landing?",
    "What is the maximum sustained wind speed at which the X9 is certified to operate safely?",
    "Who is the current Chief Executive Officer of DJI Innovations?"
]

if __name__ == "__main__":
    from pathlib import Path

    outputs = []
    for i, question in enumerate(questions, 1):
        result = answer(question)
        print(f"Q{i}. {question}")
        print(result, end="\n\n")
        outputs.append(f"**Q{i}** {result['answer']} · Sources {result['sources']}")

    readme = Path(__file__).with_name("README.md")
    intro = readme.read_text().split("## Gemini output")[0]
    readme.write_text(intro + "## Gemini output\n\n" + "\n\n".join(outputs) + "\n")
