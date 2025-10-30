
import sqlparse

sql = '''
SELECT u.id, u.email, o.amount
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE o.amount > 100
'''

parsed = sqlparse.parse(sql)[0]
for token in parsed.tokens:
    print(repr(token))
