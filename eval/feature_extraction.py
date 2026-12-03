import torch


MAX_LENGTH = 512
HEAD_LENGTH = 255
TAIL_LENGTH = 255


def head_tail_tokenize(
    texts,
    tokenizer,
    max_len=MAX_LENGTH,
    head_len=HEAD_LENGTH,
    tail_len=TAIL_LENGTH
):
    if head_len + tail_len > max_len - 2:
        raise ValueError("Head and tail lengths must leave room for special tokens.")

    start_token = (
        tokenizer.cls_token_id
        if tokenizer.cls_token_id is not None
        else tokenizer.bos_token_id
    )
    end_token = (
        tokenizer.sep_token_id
        if tokenizer.sep_token_id is not None
        else tokenizer.eos_token_id
    )
    pad_token = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else 0
    if start_token is None or end_token is None:
        raise ValueError("Tokenizer must define CLS/BOS and SEP/EOS special tokens.")

    input_ids = []
    attention_masks = []
    for text in texts:
        tokens = tokenizer.encode(str(text), add_special_tokens=False)
        if len(tokens) > max_len - 2:
            tokens = tokens[:head_len] + tokens[-tail_len:]

        tokens = ([start_token] + tokens + [end_token])[:max_len]
        padding_length = max_len - len(tokens)
        attention_masks.append([1] * len(tokens) + [0] * padding_length)
        input_ids.append(tokens + [pad_token] * padding_length)

    return (
        torch.tensor(input_ids, dtype=torch.long),
        torch.tensor(attention_masks, dtype=torch.long)
    )


def mean_pool_embeddings(hidden_states, attention_mask):
    mask = attention_mask.unsqueeze(-1).expand(hidden_states.size()).float()
    summed_embeddings = torch.sum(hidden_states * mask, dim=1)
    token_counts = torch.clamp(mask.sum(dim=1), min=1e-9)
    return summed_embeddings / token_counts
