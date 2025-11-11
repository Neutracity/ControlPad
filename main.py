
import launchpad_py as launchpad
import random
from pygame import time
from pycaw.pycaw import AudioUtilities
import keyboard


def updateSlidersFromList(slider,lp):
    for i in range(8):
        for j in range(1,9):
            if j <= 8-slider[i]:
                lp.LedCtrlXY(i,j,0,0)
            else :
                lp.LedCtrlXY(i,j,3,0)

def updateSession(slider):
    sessions = AudioUtilities.GetAllSessions()
    for i in range(len(sessions)):
        volume = sessions[i].SimpleAudioVolume
        if(i<8):

            slider[i] = int(volume.GetMasterVolume()*10+0.5)
    if(len(sessions)<len(slider)):
        for i in range(len(sessions),len(slider)):
            slider[i] = 0
    return sessions
    

def main():
    lp = launchpad.Launchpad()
    if not lp.Open() :
        print("No launchpad")
        exit()
    print("Launchpad found")
    lp.ButtonFlush()
    lp.Reset()

    grid = [[[0,0] for _ in range(9)] for _ in range(9)]


    folder = 1

    slider = [0 for _ in range(8)]

    lp.LedCtrlXY(0,0,1,0)

    lp.LedCtrlXY(8,8,0,3)
    lp.LedCtrlXY(8,7,0,3)
    lp.LedCtrlXY(8,6,0,3)

    sessions = AudioUtilities.GetAllSessions()


    sessions = updateSession(slider)


    updateSlidersFromList(slider,lp)

    count = 0

    while True:
        buts = lp.ButtonStateXY()

        if buts != []:
            if buts[2]:
                if buts[1] >= 1:

                    if buts[0] == 8 and buts[1] == 8:
                        # Start / Stop
                        keyboard.send(-179)
                    if buts[0] == 8 and buts[1] == 7:
                        # Next
                        keyboard.send(-176)
                    if buts[0] == 8 and buts[1] == 6:
                        # Previous
                        keyboard.send(-177)


                    if buts[0] < len(sessions):
                        slider[buts[0]] = 9-buts[1]
                        updateSlidersFromList(slider,lp)
                        volume = sessions[buts[0]].SimpleAudioVolume
                        if (slider[buts[0]] == 1):
                            volume.SetMasterVolume(0 ,None)
                        else:
                            volume.SetMasterVolume((slider[buts[0]])/10 ,None)
                    
        
        if count == 10:
            count = 0
            sessions = updateSession(slider)
            updateSlidersFromList(slider,lp)
            


        count+=1
        time.wait(5)

if __name__ == '__main__':
	main()