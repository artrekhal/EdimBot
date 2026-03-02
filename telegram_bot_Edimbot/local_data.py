import json
import pymorphy2

morph = pymorphy2.MorphAnalyzer(lang="ru")

questions = []
link_c_id = []
answer = {}

# загрузка json
with open("recipes.json", encoding="utf-8") as f:
    data = json.load(f)

for recipe in data["recipes"]:
    recipe_id = recipe["id"]
    ingredients = recipe["ingredients"]
    answer[recipe_id] = recipe["answer"]

    words = ingredients.split(", ")
    phrase = ""
    for word in words:
        word = morph.parse(word)[0].normal_form
        phrase += word + " "

    questions.append(phrase.strip())
    link_c_id.append(recipe_id)

transform = len(questions)
