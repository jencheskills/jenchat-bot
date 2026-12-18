from datetime import datetime
import ast
import operator
import random
import math

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BOT_NAME = "JenChatBot"
MAX_MESSAGE_LENGTH = 500

# ==========================================
# 1. CHATBOT DATABASES
# ==========================================

DICTIONARY = {
    "beautiful": {
        "meaning": "Having qualities that give pleasure to the senses or mind.",
        "example": "She has a beautiful smile.",
        "synonyms": "Attractive, lovely, gorgeous.",
    },
    "success": {
        "meaning": "The achievement of a desired goal or result.",
        "example": "Hard work is important for success.",
        "synonyms": "Achievement, accomplishment, victory.",
    },
    "confidence": {
        "meaning": "A feeling of trust in yourself and your abilities.",
        "example": "She spoke with confidence.",
        "synonyms": "Self-assurance, belief, trust.",
    },
    "intelligent": {
        "meaning": "Having the ability to learn, understand and think clearly.",
        "example": "He is an intelligent student.",
        "synonyms": "Smart, clever, brilliant.",
    },
    "motivation": {
        "meaning": "The reason or desire that makes someone work towards a goal.",
        "example": "Her family gives her motivation.",
        "synonyms": "Inspiration, encouragement, drive.",
    },
    "kindness": {
        "meaning": "The quality of being friendly, generous and considerate.",
        "example": "Kindness makes the world better.",
        "synonyms": "Goodness, compassion, generosity.",
    },
    "resilience": {
        "meaning": "The ability to recover from difficulties and challenges.",
        "example": "Resilience helps people overcome challenges.",
        "synonyms": "Strength, toughness, perseverance.",
    },
    "love": {
        "meaning": "A deep feeling of affection, care and attachment.",
        "example": "Love is expressed through care and understanding.",
        "synonyms": "Affection, devotion, fondness.",
    },
    "happiness": {
        "meaning": "A state of feeling joyful, satisfied and content.",
        "example": "Spending time with family brings happiness.",
        "synonyms": "Joy, pleasure, delight.",
    },
    "creativity": {
        "meaning": "The ability to produce original ideas or use imagination.",
        "example": "Creativity helps people solve problems.",
        "synonyms": "Imagination, originality, innovation.",
    },
    "discipline": {
        "meaning": "The ability to control yourself and consistently follow rules or plans.",
        "example": "Discipline helps you achieve your goals.",
        "synonyms": "Self-control, determination, order.",
    },
    "ambition": {
        "meaning": "A strong desire to achieve something important.",
        "example": "She has the ambition to become successful.",
        "synonyms": "Aspiration, determination, drive.",
    },
    "friendship": {
        "meaning": "A relationship of mutual affection, trust and support.",
        "example": "True friendship is built on trust.",
        "synonyms": "Companionship, bond, fellowship.",
    },
    "wisdom": {
        "meaning": "The ability to make good decisions using knowledge and experience.",
        "example": "Wisdom comes from learning and experience.",
        "synonyms": "Understanding, insight, knowledge.",
    },
}

FAQ = {
    "what's your name": f"My name is {BOT_NAME}, your friendly virtual assistant!",
    "who created you": (
        "I am JenChatBot, a rule-based chatbot created by Jennifer Ikebudu, "
        "Reg.No.: 0676, Coding/Web Development Student of CUTECH EYSAEP 2.0."
    ),
    "what can you do": (
        "I can assist with daily tasks, explain word meanings, answer FAQs "
        "and perform calculations."
    ),
    "are you human": (
        "No, I am not human. I am a computer program designed to communicate with users."
    ),
    "what's python": (
        "Python is a popular programming language used for web development, "
        "automation, data science and artificial intelligence."
    ),
    "what's javascript": (
        "JavaScript is a programming language used to make websites interactive."
    ),
    "what's html": (
        "HTML stands for HyperText Markup Language. It is used to structure web pages."
    ),
    "what's css": (
        "CSS stands for Cascading Style Sheets. It controls the appearance and design of websites."
    ),
    "what's chatbot": (
        "A chatbot is a computer program designed to communicate with people through text or voice."
    ),
    "how are you": "I'm functioning perfectly! Thank you for asking. How are you doing?",
    "thank you": "You're very welcome! I'm always happy to help.",
    "goodbye": "Goodbye! Thank you for chatting with JenChatBot. Have a wonderful day!",
}

MOTIVATIONAL_MESSAGES = [
    "Believe in yourself. Every small step brings you closer to success!",
    "Never give up. Your determination today builds your success tomorrow.",
    "You are capable of achieving great things. Keep moving forward!",
    "Great things take time. Be patient with yourself and keep growing.",
    "Your dreams are valid. Work towards them one step at a time.",
]

# ==========================================
# 2. SAFE CALCULATOR
# ==========================================

BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def evaluate_math_node(node):
    """Evaluate only explicitly permitted mathematical AST nodes."""
    if isinstance(node, ast.Expression):
        return evaluate_math_node(node.body)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS:
        left = evaluate_math_node(node.left)
        right = evaluate_math_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large.")

        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
            raise ValueError("You cannot divide by zero.")

        result = BINARY_OPERATORS[type(node.op)](left, right)

        if not math.isfinite(result) or abs(result) > 1e100:
            raise ValueError("The result is too large or invalid.")

        return result

    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPERATORS:
        return UNARY_OPERATORS[type(node.op)](evaluate_math_node(node.operand))

    raise ValueError("Invalid mathematical expression.")


def calculate_expression(expression):
    """Calculate a safe arithmetic expression without eval()."""
    expression = (
        expression.replace("×", "*")
        .replace("÷", "/")
        .replace("^", "**")
        .replace(",", "")
        .strip()
    )

    if not expression or len(expression) > 100:
        raise ValueError("Please enter a valid calculation under 100 characters.")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate_math_node(tree)
    except ZeroDivisionError:
        raise ValueError("You cannot divide by zero.")
    except (SyntaxError, TypeError, OverflowError):
        raise ValueError("Invalid calculation. Check your numbers and operators.")

    if isinstance(result, float):
        result = round(result, 10)

    return result


# ==========================================
# 3. CHATBOT HELPER FUNCTIONS
# ==========================================

def get_current_time():
    return datetime.now().strftime("%I:%M %p").lstrip("0")


def get_current_date():
    return datetime.now().strftime("%A, %B %d, %Y")


def get_word_meaning(message):
    word = message.strip()

    prefixes = ("define ", "meaning of ", "what does ")
    for prefix in prefixes:
        if word.startswith(prefix):
            word = word[len(prefix):]
            break

    word = word.removesuffix(" mean").strip(" ?.!," ).lower()

    item = DICTIONARY.get(word)
    if not item:
        return f'Sorry, "{word}" is not in my dictionary yet.\n\nTry another word.'

    return (
        f"📖 WORD: {word.upper()}\n\n"
        f"Meaning:\n{item['meaning']}\n\n"
        f"Example:\n{item['example']}\n\n"
        f"Synonyms:\n{item['synonyms']}"
    )


def get_calculation_request(message):
    expression = message

    for prefix in ("calculate ", "calc ", "what is ", "solve "):
        if expression.startswith(prefix):
            expression = expression[len(prefix):]
            break

    expression = expression.removesuffix(" equals").strip()

    replacements = {
        "multiplied by": "*",
        "divided by": "/",
        "plus": "+",
        "minus": "-",
        "times": "*",
    }

    for phrase, symbol in replacements.items():
        expression = expression.replace(phrase, symbol)

    return expression


# ==========================================
# 4. MAIN CHATBOT RESPONSE ENGINE
# ==========================================

def chatbot_response(user_message):
    message = user_message.lower().strip()

    if not message:
        return "Please type a message so I can help you."

    # Greetings
    if any(message.startswith(greeting) for greeting in (
        "hi", "hello", "hey", "good morning", "good afternoon", "good evening"
    )):
        return random.choice([
            "Hello! 👋 Welcome to JenChatBot. How can I help you today?",
            "Hey there! It's lovely to chat with you.",
            "Hello! I'm ready to assist you. What would you like to do?",
            "Hi! Welcome back. How can I make your day easier?",
        ])

    # Help and features
    if (
        "what can you do" in message
        or message == "help"
        or "show me your features" in message
    ):
        return (
            "Welcome to JenChatBot!\n\n"
            "Here are the things I can help you with:\n\n"
            "1. PERSONAL ASSISTANT\nDaily assistance, date, time and motivation.\n\n"
            "2. DICTIONARY\nDefinitions, examples and synonyms.\n\n"
            "3. FAQ\nAnswers to frequently asked questions.\n\n"
            "4. CALCULATOR\nAddition, subtraction, multiplication, division and more.\n\n"
            "Just type what you need!"
        )

    # Time and date
    if "what time" in message or message == "time":
        return f"The current time is {get_current_time()}. ⏰"

    if any(term in message for term in (
        "what date", "today's date", "today date"
    )) or message == "date":
        return f"Today's date is {get_current_date()}. 📅"

    # Motivation
    if "motivate me" in message or "inspire me" in message:
        return "✨ " + random.choice(MOTIVATIONAL_MESSAGES)

    # Reminder limitation
    if "remind me" in message or "set a reminder" in message:
        return (
            "I can help you write a reminder, but this version cannot schedule "
            "notifications or send reminders automatically."
        )

    # Daily planning
    if any(term in message for term in (
        "daily task", "organize my day", "plan my day"
    )):
        return (
            "Here is a simple daily plan:\n\n"
            "🌅 Morning:\n"
            "• Wake up and prepare for the day.\n"
            "• Review your goals.\n"
            "• Complete your most important task.\n\n"
            "☀️ Afternoon:\n"
            "• Continue your work.\n"
            "• Take a short break.\n"
            "• Handle important activities.\n\n"
            "🌙 Evening:\n"
            "• Review your progress.\n"
            "• Prepare for tomorrow.\n"
            "• Relax and get enough rest.\n\n"
            "Remember to stay consistent!"
        )

    # Dictionary
    if message.startswith(("define ", "meaning of ", "what does ")):
        return get_word_meaning(message)

    if message == "dictionary":
        return (
            "📖 WELCOME TO THE DICTIONARY!\n\n"
            "Try these examples:\n"
            "• Define beautiful\n"
            "• Define success\n"
            "• Define confidence\n"
            "• Define kindness\n"
            "• Define happiness\n"
            "• Define wisdom\n\n"
            'Type "define" followed by an available word.'
        )

    # Calculator
    if message.startswith(("calculate ", "calc ", "what is ", "solve ")):
        expression = get_calculation_request(message)

        try:
            result = calculate_expression(expression)
            return (
                "🧮 CALCULATION RESULT\n\n"
                f"Expression: {expression}\n\n"
                f"Answer: {result}"
            )
        except ValueError as error:
            return (
                "Sorry, I couldn't calculate that.\n\n"
                f"{error}\n\n"
                "Examples:\n"
                "• Calculate 20 + 30\n"
                "• Calculate 100 / 5\n"
                "• Calculate 12 * 4\n"
                "• Calculate (10 + 5) * 2\n"
                "• Calculate 2^3"
            )

    if message == "calculator":
        return (
            "🧮 WELCOME TO YOUR CALCULATOR!\n\n"
            "I can perform:\n"
            "• Addition (+)\n• Subtraction (-)\n• Multiplication (*)\n"
            "• Division (/)\n• Floor division (//)\n• Modulus (%)\n"
            "• Powers (^)\n• Brackets ()\n\n"
            "Examples:\nCalculate 25 + 15\nCalculate 100 / 4\n"
            "Calculate 12 * 5\nCalculate (10 + 5) * 2\nCalculate 2^3"
        )

    # FAQs
    if "faq" in message or "frequently asked questions" in message:
        return (
            "❔ FREQUENTLY ASKED QUESTIONS\n\n"
            "You can ask me:\n"
            "1. What's your name?\n2. Who created you?\n"
            "3. What can you do?\n4. Are you human?\n"
            "5. What's Python?\n6. What's JavaScript?\n"
            "7. What's HTML?\n8. What's CSS?\n"
            "9. What's a chatbot?\n10. How are you?\n\n"
            "Just type any question!"
        )

    # Stored FAQ answers
    for question, answer in FAQ.items():
        if question in message:
            return answer

    # Thank you and goodbye
    if "thank you" in message or "thanks" in message:
        return "You're very welcome! 😊 I'm always happy to help."

    if "goodbye" in message or message == "bye" or "see you later" in message:
        return "Goodbye! 👋 Thank you for chatting with JenChatBot. Have a wonderful day!"

    # Default response
    return (
        "I'm sorry, I don't understand that question yet.\n\n"
        "Try asking me about:\n"
        "• My features\n"
        "• Word meanings\n"
        "• Frequently asked questions\n"
        "• Mathematical calculations\n"
        "• Date and time\n\n"
        'Type "help" to see what I can do.'
    )


# ==========================================
# 5. FLASK ROUTES
# ==========================================

@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Please enter a message."}), 400

    message = message.strip()

    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify({
            "error": f"Messages must be {MAX_MESSAGE_LENGTH} characters or fewer."
        }), 400

    return jsonify({"reply": chatbot_response(message)})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "application": BOT_NAME})


# ==========================================
# 6. APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    app.run(
    host="127.0.0.1",
    port=5000,
    debug=False,
    use_reloader=False
)
