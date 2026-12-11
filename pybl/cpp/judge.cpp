#include "judge.h"

#include "formation.h"

namespace battleline
{
    int8_t judge_flag(const Flag& flag, CardSet board, int8_t turn_player)
    {
        auto full0 = flag.is_full(FIRST);
        auto full1 = flag.is_full(SECOND);

        // (1) 両側の比較. 引き分けなら先に3枚目を置いたプレイヤーが勝つ.
        //     確保できるのは手番プレイヤーのみで, 相手が勝つフラッグは相手の次の手番で確保される
        if (full0 && full1)
        {
            auto s0 = flag.strength(FIRST);
            auto s1 = flag.strength(SECOND);
            auto winner = s0 > s1 ? FIRST : s1 > s0 ? SECOND : flag.first_completer;
            return winner == turn_player ? winner : NULL_PLAYER;
        }

        // (2) 証明による確保 (手番プレイヤーのみ). 手番プレイヤーの側のみフォーメーションが完成している必要がある
        if (!flag.is_full(turn_player) || flag.is_full(to_opponent(turn_player)))
            return NULL_PLAYER;

        // 証明には盤面情報のみを用いるため, 盤面に出ていない全てのカードを相手が使える可能性がある
        auto opponent = to_opponent(turn_player);
        board |= flag.card_set(FIRST) | flag.card_set(SECOND);
        auto available = ALL_CARDS & ~board;
        auto best = best_completion(flag.cards[opponent], flag.count[opponent], available);

        // 同じ強さになっても先に完成させた側 (= 手番プレイヤー) が確保するため, 相手の最強が自分以下なら確保できる.
        // 相手がフォーメーションを完成できない (best == NULL_STRENGTH) 場合も確保できる
        if (best <= flag.strength(turn_player))
            return turn_player;

        return NULL_PLAYER;
    }
}
