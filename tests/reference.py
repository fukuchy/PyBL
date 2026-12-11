"""C++実装との突き合わせに用いる, Pythonのみで書かれた素朴な参照実装"""
from itertools import combinations

NUM_RANKS = 10
NUM_CARDS = 60

FIRST, SECOND = 0, 1

HOST, SKIRMISHER, BATTALION, PHALANX, WEDGE = range(5)


def color_of(card: int) -> int:
    return card // NUM_RANKS


def rank_of(card: int) -> int:
    return card % NUM_RANKS + 1


def formation_type(cards: list[int]) -> int:
    colors = {color_of(c) for c in cards}
    ranks = sorted(rank_of(c) for c in cards)
    same_color = len(colors) == 1
    same_rank = len(set(ranks)) == 1
    consecutive = ranks == list(range(ranks[0], ranks[0] + len(ranks)))

    if same_color and consecutive:
        return WEDGE
    if same_rank:
        return PHALANX
    if same_color:
        return BATTALION
    if consecutive:
        return SKIRMISHER
    return HOST


def strength(cards: list[int]) -> tuple[int, int]:
    """(フォーメーションの種類, 合計) のタプル. タプルの大小比較で強弱を判定できる"""
    return formation_type(cards), sum(rank_of(c) for c in cards)


def completions(partial: list[int], available: set[int]):
    candidates = sorted(available - set(partial))
    for extra in combinations(candidates, 3 - len(partial)):
        yield list(partial) + list(extra)


def best_completion(partial: list[int], available: set[int]):
    """全ての完成形を列挙して最強の強さを返す. 完成できなければ None"""
    return max((strength(c) for c in completions(partial, available)), default=None)


def worst_completion(partial: list[int], available: set[int]):
    return min((strength(c) for c in completions(partial, available)), default=None)


def judge_flag(cards: list[list[int]], first_completer, board: set[int], turn_player: int):
    """手番プレイヤーがフラッグを確保できれば turn_player を返す. 確保されなければ None"""
    full = [len(cards[p]) == 3 for p in (FIRST, SECOND)]

    # (1) 両側の比較. 確保できるのは手番プレイヤーのみ
    if all(full):
        s0, s1 = strength(cards[FIRST]), strength(cards[SECOND])
        if s0 != s1:
            winner = FIRST if s0 > s1 else SECOND
        else:
            winner = first_completer
        return winner if winner == turn_player else None

    # (2) 証明による確保: 手番プレイヤーの側のみが完成しており, 相手がどう完成させても自分に勝てない
    opponent = 1 - turn_player
    if not full[turn_player] or full[opponent]:
        return None
    mine = strength(cards[turn_player])
    available = set(range(NUM_CARDS)) - board
    if all(strength(c) <= mine for c in completions(cards[opponent], available)):
        return turn_player

    return None
