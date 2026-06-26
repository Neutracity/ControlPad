
import launchpad_py as launchpad
import random
from pygame import time
from pycaw.pycaw import AudioUtilities
import keyboard

class Page():
    def __init__(self,lp,index,update_cycle = 100):
        self.lp = lp
        self.index = index
        if(index >= 9):
            raise Exception
        self.update_cycle = update_cycle
        self.cycle_index = 0


        self.lp.LedCtrlXY(index,0,1,0)
        self.lp.LedCtrlXY(8,8,0,3)
        self.lp.LedCtrlXY(8,7,0,3)
        self.lp.LedCtrlXY(8,6,0,3)

    def onPress(self,buts):
        pass

    def update(self):
        pass


    def load(self):
        pass

    def unload(self):
        pass


class VolumeControl(Page):
    def __init__(self, lp, index,update_cycle = 100):
        super().__init__(lp, index,update_cycle)
        self.sessions = AudioUtilities.GetAllSessions()
        self.slider = [0 for _ in range(8)]

    def load(self):
        self.lp.Reset()
        self.forceUpdate()
        self.lp.LedCtrlXY(self.index,0,0,3)

    def unload(self):
        self.lp.LedCtrlXY(self.index,0,1,0)

    def onPress(self,buts):
        if buts[0] == 8 and buts[1] == 8:
            # Start / Stop
            keyboard.send(-179)
        if buts[0] == 8 and buts[1] == 7:
            # Next
            keyboard.send(-176)
        if buts[0] == 8 and buts[1] == 6:
            # Previous
            keyboard.send(-177)
        if buts[0] < len(self.sessions):
            self.slider[buts[0]] = 9-buts[1]
            self.updateSlidersFromList()
            volume = self.sessions[buts[0]].SimpleAudioVolume
            if (self.slider[buts[0]] == 1):
                volume.SetMasterVolume(0 ,None)
            elif (self.slider[buts[0]] == 8):
                volume.SetMasterVolume(1 ,None)
            else:
                volume.SetMasterVolume((self.slider[buts[0]])/10 ,None)


    def updateSlidersFromList(self):
        for i in range(8):
            for j in range(1,9):
                if j <= 8-self.slider[i]:
                    self.lp.LedCtrlXY(i,j,0,0)
                elif j-1 == 8-self.slider[i]:
                    self.lp.LedCtrlXY(i,j,1,3)
                else :
                    self.lp.LedCtrlXY(i,j,1,0)

    def updateSession(self):
        self.sessions = AudioUtilities.GetAllSessions()
        for i in range(len(self.sessions)):
            volume = self.sessions[i].SimpleAudioVolume
            if(i<8):
                self.slider[i] = int(volume.GetMasterVolume()*10+0.5)
        if(len(self.sessions)<len(self.slider)):
            for i in range(len(self.sessions),len(self.slider)):
                self.slider[i] = 0

    def update(self):
        self.cycle_index+=1
        if(self.cycle_index >= self.update_cycle):
            self.cycle_index = 0
            self.forceUpdate()

    def forceUpdate(self):
            self.updateSession()
            self.updateSlidersFromList()

class GOL(Page):
    def __init__(self, lp, index,update_cycle = 50):
        super().__init__(lp, index,update_cycle)
        
        self.grid = [[False for _ in range(8)] for _ in range(8)]
        self.running = False

        self.grid[2][1] = True
        self.grid[2][2] = True
        self.grid[2][3] = True
        self.grid[3][3] = True
        self.grid[4][2] = True
        self.forceUpdate()

    def load(self):
        self.lp.Reset()
        self.running = True
        self.lp.LedCtrlXY(self.index,0,0,3)
        for i in range(8):
            for j in range(8):
                if self.grid[i][j] :
                    self.lp.LedCtrlXY(i,j+1,3,0)


    def unload(self):
        self.running = False
        self.lp.LedCtrlXY(self.index,0,1,0)


    def onPress(self,buts):
        if buts[0] == 8 and buts[1] == 8:
            # Start / Stop
            self.running = not self.running
        if(buts[0]<8 and buts[1] > 0):
            self.grid[buts[0]][buts[1]-1] = not self.grid[buts[0]][buts[1]-1]
            if(self.grid[buts[0]][buts[1]-1]):
                self.lp.LedCtrlXY(buts[0],buts[1],3,0)
            else:
                self.lp.LedCtrlXY(buts[0],buts[1],0,0)


    def neig(self,x,y):
        count = -int(self.grid[x][y])
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                if self.grid[i%8][j%8]:
                    count+=1
        return count
    
    def printgrid(self):
        for i in range(8):
            print(self.grid[i])


    def update(self):
        self.cycle_index+=1
        if(self.cycle_index >= self.update_cycle):
            self.cycle_index = 0
            self.forceUpdate()

        

    def forceUpdate(self):
        if self.running:
            change_list = []
            for i in range(8):
                for j in range(8):
                    n = self.neig(i,j)
                    if(not self.grid[i][j] and n == 3):
                        change_list.append((i,j))
                    elif(self.grid[i][j] and not (n == 3 or n == 2)):
                        change_list.append((i,j))
            for x,y in change_list:
                self.grid[x][y] = not self.grid[x][y]
                if(self.grid[x][y]):
                    self.lp.LedCtrlXY(x,y+1,3,0)
                else:
                    self.lp.LedCtrlXY(x,y+1,0,0)




def main():
    lp = launchpad.Launchpad()
    if not lp.Open() :
        print("No launchpad")
        exit()
    print("Launchpad found")
    lp.ButtonFlush()
    lp.Reset()

    page_index = 0

    page = [None for _ in range(8)]

    page[0] = VolumeControl(lp,0)

    page[1] = GOL(lp,1)

    page[page_index].load()
    while True:
        buts = lp.ButtonStateXY()
        if buts != [] and buts[2]:
            if buts[1] >= 1:
                if(page_index >= 0 and page[page_index]):
                    page[page_index].onPress(buts)
            else:
                if(page[buts[0]]):
                    page[page_index].unload()
                    page_index = buts[0]
                    page[page_index].load()
        if(page_index >= 0 and page[page_index]):
            page[page_index].update()
        time.wait(10)

if __name__ == '__main__':
	main()