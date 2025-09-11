from otree.api import *
import random
import itertools


class Constants(BaseConstants):
    name_in_url = "public_goods_punishment"
    players_per_group = 3
    num_rounds = 2
    num_recent_rounds_to_display = 0
    endowment = 10
    efficiency_factor = round(2 / players_per_group, 3)


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    total_group_investment = models.CurrencyField(initial=0)

    def set_first_stage_earnings(self):
        players = self.get_players()

        # Ensure all players have a contribution (handle any remaining None values)
        for p in players:
            if p.public_investment is None:
                p.public_investment = Constants.endowment // 2

        self.total_group_investment = sum([p.public_investment for p in players])

        for p in players:
            p.payoff_from_private = p.endowment - p.public_investment
            p.payoff_from_public = (
                Constants.efficiency_factor * self.total_group_investment
            )
            p.gross_profit = p.payoff_from_private + p.payoff_from_public
            p.payoff = p.gross_profit


class Player(BasePlayer):
    # Existing investment field
    payoff_from_private = models.CurrencyField()
    payoff_from_public = models.CurrencyField()
    endowment = models.CurrencyField(initial=Constants.endowment)
    gross_profit = models.CurrencyField(initial=0)

    public_investment = models.CurrencyField(
        min=0,
        max=Constants.endowment,
        initial=None,
        verbose_name="How much would you like to contribute to the public pool?",
    )

    # Fixed control question fields - remove widget conflicts
    control_question_1a = models.IntegerField(
        verbose_name="What is your income (in tokens)?",
        min=0,
        max=100,
        blank=True,
        null=True,
    )

    control_question_1b = models.IntegerField(
        verbose_name="What is your income (in tokens)?",
        min=0,
        max=100,
        blank=True,
        null=True,
    )

    control_question_2a = models.IntegerField(
        verbose_name="What is your income (in tokens)?",
        min=0,
        max=100,
        blank=True,
        null=True,
    )

    control_question_2b = models.IntegerField(
        verbose_name="What is your income (in tokens)?",
        min=0,
        max=100,
        blank=True,
        null=True,
    )
