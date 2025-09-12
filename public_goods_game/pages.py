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
        return self.round_number == 1


# control questions to ensure understanding
class ControlQuestions(Page):
    form_model = "player"
    form_fields = [
        "control_question_1a",
        "control_question_1b",
        "control_question_2a",
        "control_question_2b",
    ]

    def is_displayed(self):
        return self.round_number == 1

    def error_message(self, values):
        solutions = {
            "control_question_1a": 6,
            "control_question_1b": 20,
            "control_question_2a": 11,
            "control_question_2b": 13,
        }

        for field_name, correct_answer in solutions.items():
            submitted_value = values.get(field_name)
            if submitted_value != correct_answer:
                return "Some answers are incorrect. Please review the instructions and try again."

        return None


# Wait page before each round starts
class RoundStartWaitPage(WaitPage):
    title_text = "Waiting for all players"
    body_text = "Please wait while other players join this round..."

    wait_for_all_players = True

    def is_displayed(self):
        return self.round_number > 0


class Contribution(Page):
    form_model = "player"
    form_fields = ["public_investment"]

    timeout_seconds = 60

    def get_timeout_seconds(self):
        return 60

    @property
    def timeout_submission(self):
        if self.round_number > 1:
            previous_round_group = self.group.in_round(self.round_number - 1)
            previous_contributions = [
                p.public_investment
                for p in previous_round_group.get_players()
                if p.public_investment is not None
            ]

            if previous_contributions:
                avg_contribution = round(
                    sum(previous_contributions) / len(previous_contributions)
                )
                return {"public_investment": avg_contribution}
            else:
                return {"public_investment": Constants.endowment // 2}
        else:
            return {"public_investment": Constants.endowment // 2}

    def before_next_page(self):
        if self.player.public_investment is None:
            if self.round_number > 1:
                previous_round_group = self.group.in_round(self.round_number - 1)
                previous_contributions = [
                    p.public_investment
                    for p in previous_round_group.get_players()
                    if p.public_investment is not None
                ]

                if previous_contributions:
                    avg_contribution = round(
                        sum(previous_contributions) / len(previous_contributions)
                    )
                    self.player.public_investment = avg_contribution
                else:
                    self.player.public_investment = Constants.endowment // 2
            else:
                self.player.public_investment = Constants.endowment // 2

    def vars_for_template(self):
        return {
            "timeout_seconds": self.timeout_seconds,
            "round_number": self.round_number,
        }


class GroupWaitPage(WaitPage):
    def after_all_players_arrive(self):
        for player in self.group.get_players():
            if player.public_investment is None:
                if self.round_number > 1:
                    previous_round_group = self.group.in_round(self.round_number - 1)
                    previous_contributions = [
                        p.public_investment
                        for p in previous_round_group.get_players()
                        if p.public_investment is not None
                    ]

                    if previous_contributions:
                        avg_contribution = round(
                            sum(previous_contributions) / len(previous_contributions)
                        )
                        player.public_investment = avg_contribution
                    else:
                        player.public_investment = Constants.endowment // 2
                else:
                    player.public_investment = Constants.endowment // 2

        self.group.set_first_stage_earnings()


class FirstStageResults(Page):
    timeout_seconds = 30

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
            "timeout_seconds": self.timeout_seconds,
        }


class FinalRoundResults(Page):
    timeout_seconds = 30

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
            timeout_seconds=self.timeout_seconds,
        )


class FinalGameResults(Page):
    timeout_seconds = 30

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

        # Calculate dollar amount (multiply by 2)
        player_dollar_amount = player_accumulated_payoff * 2

        return dict(
            player_accumulated_payoff=player_accumulated_payoff,
            player_dollar_amount=player_dollar_amount,  # Add this calculated value
            timeout_seconds=self.timeout_seconds,
        )


page_sequence = [
    IntroductionPage,
    ControlQuestions,
    RoundStartWaitPage,
    Contribution,
    GroupWaitPage,
    FirstStageResults,
    FinalRoundResults,
    FinalGameResults,
]
