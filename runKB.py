from pyswip import Prolog
from dotenv import load_dotenv
import json
import os

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_chroma import Chroma

load_dotenv()

prolog = Prolog()
prolog.consult("task8KB.pl")
prolog.consult("tracer.pl")

with open("family_questions.json", "r") as f:
    tests = json.load(f)
# --------------------------------------------------
# LangChain LLM
# --------------------------------------------------
llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)
# --------------------------------------------------
# Load Prolog knowledge base as documents
# --------------------------------------------------
def load_kb_documents(filename):
    documents = []

    with open(filename, "r") as f:
        for line in f:
            line = line.strip()

            # Ignore blank lines
            if not line:
                continue

            documents.append(
                Document(
                    page_content=line,
                    metadata={"source": filename}
                )
            )

    return documents


kb_documents = load_kb_documents("task8KB.pl")

# --------------------------------------------------
# Create vector store
# --------------------------------------------------
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vectorstore = Chroma.from_documents(
    documents=kb_documents,
    embedding=embeddings,
    collection_name="family_kb"
)

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 5}
)

SYSTEM_PROMPT = """
You convert English questions into Prolog queries.

Use the retrieved knowledge base context to understand
which facts and rules are relevant to the question.

Available predicates include:

female(Person).
male(Person).

parent(Parent, Child).

mother(Mother, Child).
father(Father, Child).

son(Son, Parent).
daughter(Daughter, Parent).

sibling(Person1, Person2).

grandparent(Grandparent, Grandchild).
grandmother(Grandmother, Grandchild).
grandfather(Grandfather, Grandchild).

Rules:

- Return ONLY the Prolog query.
- Do not include explanations.
- Do not wrap the answer in code blocks.
- Do not include a trailing period.
- Use variables like X when the answer is unknown.

Examples:

Question:
Who is Araya's mother?

Answer:
mother(X, araya)

Question:
Who is Ryoshu's father?

Answer:
father(X, ryoshu)

Question:
Is Ryoshu the mother of Araya?

Answer:
mother(ryoshu, araya)
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    (
        "human",
        """
Relevant knowledge base context:

{context}

Question:
{question}
"""
    )
])


# --------------------------------------------------
# LangChain query-generation chain
# --------------------------------------------------

query_chain = prompt | llm


def generate_query(question):
    # Retrieve relevant KB information
    documents = retriever.invoke(question)

    # Combine retrieved documents into context
    context = "\n".join(
        document.page_content
        for document in documents
    )

    # Send question + retrieved context to LLM
    response = query_chain.invoke({
        "question": question,
        "context": context
    })

    return response.content.strip(), documents


# --------------------------------------------------
# Execute Prolog query
# --------------------------------------------------

def execute_query(query):
    try:
        return list(prolog.query(query))
    except Exception as e:
        print(f"Prolog Error: {e}")
        return None

# --------------------------------------------------
# Get inference trace
# --------------------------------------------------

def get_inference_trace(query, answer):
    try:
        if answer == "no":
            trace_query = f"trace_failure({query}, Trace)"
        elif answer != "error":
            trace_query = f"trace_query({query}, Trace)"
        else:
            return None

        results = list(prolog.query(trace_query))

        if not results:
            return None

        return results[0]["Trace"]

    except Exception as e:
        print(f"Trace Error: {e}")
        return None
    
# --------------------------------------------------
# Format trace
# --------------------------------------------------

def format_trace(trace):
    if trace is None:
        return "No inference trace available."

    lines = []

    for i, step in enumerate(trace, start=1):

        if step.startswith("fact("):
            lines.append(f"{i}. {step[5:-1]} [FACT]")

        elif step.startswith("derived("):
            lines.append(f"{i}. {step[8:-1]} [DERIVED]")

        elif step.startswith("required("):
            lines.append(f"{i}. {step[9:-1]} [REQUIRED]")

        elif step.startswith("not_found("):
            lines.append(f"{i}. {step[10:-1]} [NOT FOUND]")

        elif step.startswith("satisfied("):
            lines.append(f"{i}. {step[10:-1]} [SATISFIED]")

        elif step.startswith("failed("):
            lines.append(f"{i}. {step[7:-1]} [FAILED]")

        else:
            lines.append(f"{i}. {step}")

    return "\n".join(lines)

# --------------------------------------------------
# Normalize result
# --------------------------------------------------

def normalize_result(result):
    if result is None:
        return "error"

    if result == []:
        return "no"

    if result == [{}]:
        return "yes"

    first = result[0]

    if len(first) == 1:
        return list(first.values())[0]

    return str(result)


# --------------------------------------------------
# Run tests
# --------------------------------------------------

results_file = "results.txt"

correct = 0

with open(results_file, "w") as f:

    for test in tests:

        question = test["question"]

        query, retrieved_documents = generate_query(question)

        result = execute_query(query)

        answer = normalize_result(result)
        
        trace = get_inference_trace(query, answer)
        formatted_trace = format_trace(trace)

        if answer == test["expected"]:
            status = "✓ Correct"
            correct += 1
        else:
            status = "✗ Incorrect"

        retrieved_context = "\n".join(
            document.page_content
            for document in retrieved_documents
        )

        output = (
            "=" * 60 + "\n"
            f"Question: {question}\n\n"
            f"Retrieved Context:\n{retrieved_context}\n\n"
            f"Generated Query: {query}\n"
            f"Predicted: {answer}\n"
            f"Expected : {test['expected']}\n"
            f"{status}\n\n"
            f"Inference Trace:\n"
            f"{formatted_trace}\n"
        )

        print(output)
        f.write(output)


    accuracy = (
        "\n"
        f"Accuracy: {correct}/{len(tests)} "
        f"({100 * correct / len(tests):.1f}%)\n"
    )

    print(accuracy)
    f.write(accuracy)