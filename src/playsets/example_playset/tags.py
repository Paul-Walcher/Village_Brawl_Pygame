from templates.tag_template import *

class General_Card_Tags:

    ITEM_GENERATOR = "Item_Generator"
    ITEM_CONSUMER = "Item_Consumer"

    HEALING = "Healing"
    HEALING_TOKEN_GENERATOR = "Healing_Token_Generator"
    HEALING_TOKEN_CONSUMER = "Healing_Token_Consumer"
    HEALING_TOKEN = "Healing_Token"

#colors
HEALING_COLOR = (0, 255, 0)
ITEM_COLOR = (0, 0, 255)

class Healing_Tag(General_Card_Tag_Template):

    def __init__(self, healing_factor: int):#healing factor means how much lives are healed
        super().__init__(General_Card_Tags.HEALING, HEALING_COLOR)

        self.healing_factor: int = healing_factor

class Healing_Token(General_Card_Tag_Template):

    def __init__(self):
        super().__init__(General_Card_Tags.HEALING_TOKEN, HEALING_COLOR)


class Healing_Token_Generator(General_Card_Tag_Template):

    def __init__(self, amount_generated: int):
        super().__init__(General_Card_Tags.HEALING_TOKEN_GENERATOR, HEALING_COLOR)

        self.amount_generated: int = amount_generated

class Healing_Token_Consumer(General_Card_Tag_Template):

    def __init__(self, amount_consumed: int):
        super().__init__(General_Card_Tags.HEALING_TOKEN_CONSUMER, HEALING_COLOR)

        self.amount_consumed: int = amount_consumed


class Item_Generator(General_Card_Tag_Template):

    def __init__(self, items_generated: int):#items generated is a dict of item_enum: amount
        super().__init__(General_Card_Tags.ITEM_GENERATOR, ITEM_COLOR)

        self.items_generated: int = items_generated


class Item_Consumer(General_Card_Tag_Template):

    def __init__(self, items_consumed: int):#items consumed is a dict of item_enum: amount
        super().__init__(General_Card_Tags.ITEM_CONSUMER, ITEM_COLOR)

        self.items_consumed: int = items_consumed
