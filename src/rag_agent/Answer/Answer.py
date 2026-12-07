class Answer:
    def __init__(self) -> None:
        """"generates an instance of answer"""
        from transformers import AutoTokenizer, AutoModelForCausalLM
        model_name = "Qwen/Qwen3-0.6B"

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)

    def answer(self, query: str, context: list[str]) -> str:
        """"Returns a LLM response from the query given"""
        context_str = "\n\n---\n\n".join(
            f"{text}" for text in context
        )
        messages = [
            {"role": "system",
             "content": "Juste respond out of the given context.\nIf " +
             "the context does not contain the answer, say you don't know.."},
            {"role": "user",
             "content": f"Contexte:\n{context_str}\n\nQuestion: {query}"},
        ]

        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,  # voir remarque plus bas
        )

        inputs = self.tokenizer(prompt, return_tensors="pt")
        outputs = self.model.generate(**inputs, max_new_tokens=512)

        generated = outputs[0][inputs["input_ids"].shape[1]:]
        answer = self.tokenizer.decode(generated, skip_special_tokens=True)
        if not isinstance(answer, str):
            raise TypeError("Wrong usage of tokenizer")
        return answer
