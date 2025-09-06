import disnake
from disnake.ext import commands
from config import EMBED_COLOR, ROLE_ADMIN
import sqlite3

with sqlite3.connect('character.db') as db:
    cursor = db.cursor()

class Items(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.slash_command(name='add_items', description='Добавить предмет игроку')
    @commands.has_any_role(ROLE_ADMIN[0], ROLE_ADMIN[1])
    async def add_items(self, inter, name: str = commands.Param(name='имя', description='Имя персонажа, которому вы хотите добавить предмет'), item: str = commands.Param(name='предмет', description='Какой предмет вы хотите добавить'), coefficient: float = commands.Param(name='восполняет', description='Сколько выносливости восполняет предмет (можно дес. дробью)')):
        try:
            # Формируем строку с предметом и коэффициентом
            item_with_coefficient = f"{item} ({coefficient})"
            
            # Обновляем запись в базе данных
            cursor.execute('UPDATE character SET items = ? WHERE name = ?', (item_with_coefficient, name))
            db.commit()
            
            # Отправляем сообщение об успешном добавлении предмета
            await inter.response.send_message(f"Предмет {item_with_coefficient} успешно добавлен персонажу {name}.")
        except Exception as e:
            print(f'Ошибка при добавлении предмета: {e}')
            await inter.response.send_message("Произошла ошибка при добавлении предмета.", ephemeral=True)

    @commands.slash_command(name='remove_item', description='Удалить предмет у персонажа')
    async def remove_item(self, inter, name: str = commands.Param(name='имя', description='Имя персонажа, у которого вы хотите удалить предмет'), item: str = commands.Param(name='предмет', description='Название предмета, который вы хотите удалить')):
        try:
            # Получаем текущие предметы персонажа
            cursor.execute('SELECT items FROM character WHERE name = ?', (name,))
            result = cursor.fetchone()

            if result:
                items = result[0]
                # Удаляем предмет из строки
                updated_items = items.replace(f"{item} (", "").replace(")", "")

                # Обновляем запись в базе данных
                cursor.execute('UPDATE character SET items = ? WHERE name = ?', (updated_items, name))
                db.commit()

                # Отправляем сообщение об успешном удалении предмета
                await inter.response.send_message(f"Предмет {item} успешно удален у персонажа {name}.")
            else:
                await inter.response.send_message(f"Персонаж с именем {name} не найден.", ephemeral=True)
        except Exception as e:
            print(f'Ошибка при удалении предмета: {e}')
            await inter.response.send_message("Произошла ошибка при удалении предмета.", ephemeral=True)

def setup(client):
    client.add_cog(Items(client))