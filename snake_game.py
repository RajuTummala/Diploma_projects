import pygame
import random

pygame.init()

width,heigth = 600,600
game_screen =pygame.display.set_mode((width,heigth))
pygame.display.set_caption("snake_game_1stpj")

snake_head = width/2
snake_tail = heigth/2
clock=pygame.time.Clock()
move_head = 0
move_tail = 0

food_x,food_y=random.randrange(0,width)//10*10,random.randrange(0,heigth)//10*10

store_food=[(snake_head,snake_tail)]
def display_snake():
    global snake_head,snake_tail,food_x,food_y
    snake_head = (snake_head + move_head)%width
    snake_tail = (snake_tail + move_tail)%heigth
    
    if((snake_head, snake_tail) in store_food[1:]):
        print("game over!!!")
        quit()
        
    store_food.append((snake_head,snake_tail))
    if(food_x==snake_head  and food_y == snake_tail):
        food_x,food_y=random.randrange(0,width)//10*10,random.randrange(0,heigth)//10*10
    else:
        del store_food[0]

    game_screen.fill((0,0,0))
    pygame.draw.rect(game_screen,(0,255,0),[food_x,food_y,10,10])
    for (x,y) in store_food:
        pygame.draw.rect(game_screen,(255,255,255),[x,y,10,10])
    pygame.display.update()
    

while True:
    events=pygame.event.get()
    for event in events:
        if (event.type == pygame.QUIT):
            pygame.QUIT
            quit()
        if(event.type==pygame.KEYDOWN):
            if(event.key==pygame.K_LEFT):
                move_head = -10
                move_tail = 0
            elif(event.key==pygame.K_RIGHT):
                move_head = 10
                move_tail = 0
            elif(event.key==pygame.K_UP):
                move_head = 0
                move_tail = -10
            elif(event.key==pygame.K_DOWN):
                 move_head = 0
                 move_tail = 10

    
    display_snake()
    clock.tick(12)
