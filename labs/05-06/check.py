from mini1c import run
from datetime import date
from pathlib import Path
for day,word in [(5,'рабочий день'),(6,'суббота'),(7,'воскресенье')]:
    log=[]
    run(Path('program.bsl').read_text(encoding='utf8'),lambda:date(2024,1,day),log.append)
    assert log==['Сегодня '+word+'.',1,1,2,6,24,120],log
print('Mini-1C OK')
