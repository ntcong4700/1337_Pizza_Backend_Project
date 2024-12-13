import logging

from sqlalchemy.orm import Session

from app.database.models import PizzaType


def ingredients_are_available(pizza_type: PizzaType):
    if pizza_type.dough.stock == 0:
        logging.info('Not enough stock of dough: {}'.format(pizza_type.dough.name))
        return False

    for topping_quantity in pizza_type.toppings:
        if topping_quantity.topping.stock < topping_quantity.quantity:
            logging.info('Not enough stock of topping: {}\n'
                         'Current stock: {}, need: {}'
                         .format(topping_quantity.topping.name,
                                 topping_quantity.topping.stock,
                                 topping_quantity.quantity))
            return False

    return True


def reduce_stock_of_ingredients(pizza_type: PizzaType, db: Session):
    pizza_type.dough.stock -= 1
    logging.info('Reduced stock of dough {}.'.format(pizza_type.dough.name))
    for topping_quantity in pizza_type.toppings:
        topping_quantity.topping.stock -= topping_quantity.quantity
        logging.info('Reduced stock of topping {}.'.format(topping_quantity.topping.name))

    db.commit()


def increase_stock_of_ingredients(pizza_type: PizzaType, db: Session):
    pizza_type.dough.stock += 1
    logging.info('Increased stock of dough {}.'.format(pizza_type.dough.name))

    for topping_quantity in pizza_type.toppings:
        topping_quantity.topping.stock += topping_quantity.quantity
        logging.info('Increased stock of topping {}.'.format(topping_quantity.topping.name))

    db.commit()
