"""Find similar PAST tickets (dev set only — the test set is never indexed)."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


def ticket_text(row):
    # Title counts double: it is the most informative field.
    return f"{row['title']} {row['title']} {str(row['first_comment'])[:1500]}"


class PastTickets:
    def __init__(self, dev_df):
        self.df = dev_df.reset_index(drop=True)
        self.vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.5, sublinear_tf=True,
                                   stop_words="english")
        self.X = self.vec.fit_transform(self.df.apply(ticket_text, axis=1))

    def similar(self, row, k=8):
        sims = linear_kernel(self.vec.transform([ticket_text(row)]), self.X).ravel()
        sims[self.df.id.values == row["id"]] = -1        # leave-one-out when scoring dev tickets
        idx = np.argsort(-sims)[:k]
        return [dict(title=self.df.title[i], final_team=self.df.final_team[i],
                     rule_pick=self.df.rule_pick[i], bounced=bool(self.df.bounced[i]),
                     similarity=round(float(sims[i]), 3)) for i in idx]
