#Maya Ostiguy Hopp ID:40175258 
#Nabila Tabassum ID:

This file will explain how to run and test the programs out for the COEN 366 project.

Note the following codes have only been testes on a windows device so the debug mode may only work on windows.
Also in terms of simplicity the port number is already provided in the code and the ip addrress is implmented to alrready fetech the user ip adrres without them typing it in.

To run programs:
1. Need to install bitarray library and have some sort of python ide installed on your device already
 - In you cmd termnal type pip install bitarray. After a few minutes you should see the bitaaray libfrary downloaded
2. Need to open command prompt in your terminal. Will need two terminals one for server and one for client
3. Navigate to the area where you saved the file you want to run in the command terminal
4. Type python or python3 file_name.py where file_name is the file you want to run. Eg. client.py or server.py
 - Make sure to run the server.py file before the client.py
 - For Debug mode you need to specify 0 = dubug mode 0ff or 1 = debug mode on after calling the file name (ex. server.py 1)
5. Choose a type of protocol you want to use both for the server and client side. Ensure you choose the same one for both. (EX. server = UDP then client also need to be UDP and vise versa)

Test programs:
1. Run server and client files
2. Chooses a type of connection (Note. Ip and port number are already defined)
3. Type a command on the client side
 - If in debug mode the data ing=formation and opcode will be printed on the console for client and server
 - Else you will only see corresonding text 
4. There should already be some files locted in the server_db and client_db that can be used for the change, put, summary and get commands.
 Summary:
 - The fille math.txt and tester.txt can be used to check the summarry command. 
 - You need to ensure that the file exsist on the server_db folder or else the command should give an error warning
 - The file needs to only contain numbers
 - The command will make a file on the server side called summar.txt and will print the results on the client side from the file
 - The summarry.txt will contain the min,max and average from the file being called 
 (ex. summary math.txt)

 Change:
 - The change commands needs the old_file_name and then the new file_name 
 - The file on the server side should change name to the new file name
 - If the file does not exist on the server side an error message should appear
 (ex. change hello.txt h.txt)

* Note put and get should work with different types of documents such as png and pdf
 Get:
 - This will transfer a file from theserver side to the client side
 - Just need to type get file_name, where file_name is the file you want to transfer over
 - Also need to have a file with less than 31 character or else a warning will appear
 - If the file cannot be fount than an error not found message will appear
 (ex. get sometext.txt)

 Put:
- Similar to get command except that it will transfer a file from the client to the server
- Same thing file lenght cannot exceed 31 characters
-If file not found then error messgae will appear
 (ex. put hello.txt)

 Help:
 - typing help will give the user a list of commands that can be run by the server
 (help)

 Bye:
 - This should close the connection between the server and client and terminate both scripts.
 - Messages on client and server should appear as well
 (bye)