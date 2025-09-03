from otree.api import *
from .models import Constants


class IntroductionPage(Page):
    def vars_for_template(self):
        return dict(
            group_size=Constants.players_per_group,
            endowment=Constants.endowment,
            num_rounds=Constants.num_rounds,
            efficiency_factor=Constants.efficiency_factor,
        )

    def is_displayed(self):
        # Show this page only on the first round
        return self.round_number == 1


class Contribution(Page):
    form_model = "player"
    form_fields = ["public_investment"]

    def before_next_page(self):
        pass

    def vars_for_template(self):
        return dict(
            round_number=self.round_number,
            endowment=Constants.endowment,
        )

    def error_message(self, values):
        if sum(values.values()) > Constants.endowment:
            return "The sum of your investments cannot exceed your endowment."


class GroupWaitPage(WaitPage):
    def after_all_players_arrive(self):
        self.group.set_first_stage_earnings()


class FirstStageResults(Page):
    def vars_for_template(self):
        group = self.group
        all_contributions = [
            p.public_investment if p.public_investment is not None else 0
            for p in group.get_players()
        ]
        contributions_string = ", ".join(str(contrib) for contrib in all_contributions)
        total_group_investment = sum(all_contributions)
        return {
            "all_contributions": contributions_string,
            "total_group_investment": total_group_investment,
            "player": self.player,
            "round_number": self.round_number,
        }


class FinalRoundResults(Page):
    def is_displayed(self):
        return self.player.participant.vars.get("punishment_condition")

    def vars_for_template(self):
        accumulated_payoff = sum(
            player.payoff for player in self.player.in_all_rounds()
        )
        return dict(
            punishment_reduction_percentage=min(
                1, int(self.player.received_punishment) / 10
            )
            * 100,
            round_number=self.round_number,
            accumulated_payoff=accumulated_payoff,
        )


class FinalGameResults(Page):
    def is_displayed(self):
        return self.round_number == Constants.num_rounds

    def vars_for_template(self):
        player_accumulated_payoff = sum(
            (
                player.payoff
                if self.player.participant.vars.get("punishment_condition")
                else player.gross_profit
            )
            for player in self.player.in_all_rounds()
        )
        return dict(player_accumulated_payoff=player_accumulated_payoff)


page_sequence = [
    IntroductionPage,
    Contribution,
    GroupWaitPage,
    FirstStageResults,
    FinalRoundResults,
    FinalGameResults,
]
