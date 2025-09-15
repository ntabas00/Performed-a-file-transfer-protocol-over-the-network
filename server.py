#Maya OStiguy Hopp ID:40175258
#Nabila Tabassum ID:40109039

#Server file 

import socket
import struct
import sys
import bitarray
import os
import statistics

serverPort = 1200   #can change this if we want to
ip = socket.gethostbyname(socket.gethostname()) #allows to get ip address 
address = (ip, serverPort)
size = 1024     #buffer size 
format = "utf-8"

#assuming file only contains numbers
def summary_request(file_name):
    try:
        with open(file_name, "r") as file:
            number = [float(line.strip()) for line in file]
            maximum = max(number)
            minimum = min(number)
            average = statistics.mean(number)
            #stores info in summary.txt file
            summary = f"Maximum: {maximum}\nMinumun: {minimum}\nAverage: {average}"
            with open("summary.txt", 'w') as f_summary:
                f_summary.write(summary)
            return True , summary
    except FileNotFoundError:
        return False, "Error: File not found"
    except Exception as exception:
        return False, f"Error: {str(exception)}"
    
def help_request():
    help_info = "List of commands: put, get, change summarry, help , bye"
    #print(help_info) #print on server side
    return help_info

#Note !B = Big Endian representation and I = unsingne integer 4 bytes in the struct library
def send_response(connection_socket, res_code, data=None):
    if data:
        data_length = len(data)
        response = struct.pack("!BI", int(res_code), data_length)
        response += data.encode()
    else:
        #B = unsinged caracter = 1 byte 
        #I = unsigne int = 4 bytes
        response = struct.pack("!B", int(res_code))
    connection_socket.send(response)
    if DEBUG_MODE:
        print(f"Sent response: Res_code={res_code}, Data={data}")

def receive_file(connection_socket, file_name):
    #receive file size and !Q = Big endian and long unsinged int
    f_size = struct.unpack("!Q", connection_socket.recv(8))[0]

    # recive File Data 
    f_data = b""    #b = bytes
    while len(f_data) < f_size:
        chunk = connection_socket.recv(min(f_size - len(f_data), size))
        if not chunk:
            break
        f_data += chunk
    
    #save file -> Writing file to server
    with open(file_name, "wb") as file:
        file.write(f_data)
    print(f"File {file_name} Saved\nSize: {f_size} bytes")

def send_file(connection_socket, file_name):
    try:
        with open(file_name, "rb") as file:
            f_size = os.path.getsize(file_name)
            connection_socket.send(struct.pack("!Q", f_size))
            if f_size > 0:
                for _ in range(0, f_size, size):
                    chunk = file.read(size)
                    connection_socket.send(chunk)
                print(f"File {file_name} sent\nSize: {f_size} bytes")
                send_response(connection_socket, '001', f"{file_name} downloaded")
    except FileNotFoundError:
        print(f"Error: {file_name} not found.")
        send_response(connection_socket, "011", f"Error: {file_name} Not Found")

def server_tcp():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(address)
    server_socket.listen()
    print("The service is ready to receive TCP")
    connection_socket, addr = server_socket.accept()
    print("New Connection added")

    while True:
        request = connection_socket.recv(size)
        if not request:
            break  # Exit the loop if the client disconnects
        opcode_bits = bitarray.bitarray()
        opcode_bits.frombytes(request[:1])
        if DEBUG_MODE:
            print(f"Received request: Opcode={opcode_bits.to01()}") #converts binary -> string
        """Example int('00000100',2) = 4"""

        opcode = int(opcode_bits.to01(), 2) #converts the binary string to inter
    
        if opcode == 0:  # put (client -> server opcode = 000) 
            #Getting file name from request
            _,f_name = struct.unpack("!BI", request[:5])
            f_name_length = f_name
            f_name = request[5:5 + f_name_length].decode(format)
            print(f"Put: {f_name} was uploaded")
            receive_file(connection_socket, f_name)

            try:
                send_response(connection_socket, '000', f"{f_name} uploaded")
            except FileNotFoundError:
            #011 = file not found
                send_response(connection_socket,"011", f"{f_name} Not Found")

        elif opcode == 1:  # get (client -> server opcode = 001) 
            print("Get File name: ")
            _,f_name = struct.unpack("!BI", request[:5])
            f_name_length = f_name
            f_name = request[5:5 + f_name_length].decode(format)
            try:
                print(f"Get: {f_name} request")
                # send_response(connection_socket, '001', f"{f_name} downloaded")
                send_file(connection_socket, f_name)
            except FileNotFoundError:
                send_response(connection_socket,"011", f"{f_name} Not Found")

        elif opcode == 3:  # summary (client -> server opcode = 011) 
            _, f_name = struct.unpack("!BI", request[:5])
            f_name_length = f_name
            f_name = request[5:5 + f_name_length].decode(format)
            # f_name = request[5:5 + f_name].decode(format)
            success, response = summary_request(f_name)
            # print("Summary: ")
            if success:
                send_response(connection_socket, '010', response)
            else:
                send_response(connection_socket, "011", response)

        elif opcode == 2:  # change (client -> server opcode = 010) 
            _, data_length = struct.unpack("!BI", request[:5])
            data = request[5:5 + data_length].decode(format)
            old_file_name, new_file_name = data.split(" ", 1)
            
            print(f"Change file name request received: Old File Name={old_file_name}, New File Name={new_file_name}")
    
            try:
                print(f"Attempting to change file name: '{old_file_name}' to '{new_file_name}'")
                os.rename(old_file_name, new_file_name)
                print(f"Change file name: {old_file_name} to {new_file_name} ")
                send_response(connection_socket, '000', f"File name change success from {old_file_name} to {new_file_name}")
            except FileNotFoundError:
                print(f"Error: {old_file_name} Not Found")
                send_response(connection_socket,"101", f"Error: {old_file_name} Not Found")
            except Exception as e:
            #101 = file change uncessful
                send_response(connection_socket,"100", f"Error:{str(e)}")

        elif opcode == 4:  # help  (client -> server opcode = 100) 
            help_info = help_request()
            send_response(connection_socket, '110', help_info)

        elif opcode == 7:  # bye
            send_response(connection_socket, '111', "bye")
            connection_socket.close()  # Close connection
            break

        else:
            print(f"Invalid opcode received: {opcode}")
            send_response(connection_socket, '100', "Invalid opcode")
            print("Response sent")

    print("Connection to client is closed")


"""UDP Server function and info starts here"""
def send_response_udp(socket, address, res_code, data=None):
    if data:
        data_length = len(data)
        response = struct.pack("!BI", int(res_code), data_length)
        response += data.encode()
    else:
        response = struct.pack("!B", int(res_code))

    socket.sendto(response, address)

    if DEBUG_MODE:
        print(f"Sent response: Res_code={res_code}, Data={data}")

def receive_request_udp(socket):
    request_data, client_address = socket.recvfrom(size)
    opcode = struct.unpack("!B", request_data[:1])[0]
    data_length = struct.unpack("!I", request_data[1:5])[0]
    data = request_data[5:5 + data_length].decode()
    print(f"Received request: Opcode={opcode}, Data={data}")
    return opcode, data, client_address

def receive_file_udp(socket, file_name):
    f_size_data, _ = socket.recvfrom(8)
    f_size = struct.unpack("!Q", f_size_data)[0]
    f_data = b""
    while len(f_data) < f_size:
        chunk, _ = socket.recvfrom(min(f_size - len(f_data), size))
        if not chunk:
             break
        f_data += chunk

    with open(file_name, "wb") as file:
        file.write(f_data)
    print(f"File {file_name} Saved\nSize: {f_size} bytes")

def send_file_udp(socket, file_name):
    try:
        with open(file_name, "rb") as file:
            f_size = os.path.getsize(file_name)
            socket.sendto(struct.pack("!Q", f_size), address)

            if f_size > 0:
                while True:
                    chunk = file.read(size)
                    if not chunk:
                        break
                    socket.sendto(chunk, address)
                print(f"File {file_name} sent\nSize: {f_size} bytes")
                send_response_udp(socket, address, '001', f"{file_name} downloaded")
    except FileNotFoundError:
        print(f"Error: {file_name} not found.")
        send_response_udp(socket, address, "011", f"Error: {file_name} Not Found")

def server_udp():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind(address)
    print("The service is ready to receive UDP")
    print(f"IP addres: {ip} and port: {serverPort}")
    while True:
        request_data, s_address = server_socket.recvfrom(size)
        opcode_bits = bitarray.bitarray()
        opcode_bits.frombytes(request_data[:1])

        if DEBUG_MODE:
            print(f"Received request: Opcode={opcode_bits.to01()}")

        opcode = int(opcode_bits.to01(), 2)

        if opcode == 0:  # put
            _, f_name_length = struct.unpack("!BI", request_data[:5])
            f_name = request_data[5:5 + f_name_length].decode(format)
            opcode, f_name, s_address = receive_request_udp(server_socket)
            print(f"Put: {f_name} was uploaded")
            receive_file_udp(server_socket, f_name)
            try:
                send_response_udp(server_socket, s_address, '000', f"{f_name} uploaded")
            except FileNotFoundError:
                send_response_udp(server_socket, s_address, "011", f"{f_name} Not Found")

        elif opcode == 1:  # get
            _, f_name_length = struct.unpack("!BI", request_data[:5])
            f_name = request_data[5:5 + f_name_length].decode(format)
            try:
                print(f"Get: {f_name} request")
                send_file_udp(server_socket, f_name)
            except FileNotFoundError:
                send_response_udp(server_socket, s_address, "011", f"{f_name} Not Found")

        elif opcode == 3:  # summary
            _, f_name_length = struct.unpack("!BI", request_data[:5])
            f_name = request_data[5:5 + f_name_length].decode(format)
            success, response = summary_request(f_name)

            if success:
                send_response_udp(server_socket, s_address, '010', response)
            else:
                send_response_udp(server_socket, s_address, "011", response)

        elif opcode == 2:  # change
            _, data_length = struct.unpack("!BI", request_data[:5])
            data = request_data[5:5 + data_length].decode(format)
            old_file_name, new_file_name = data.split(" ", 1)

            print(f"Change file name request received: Old File Name={old_file_name}, New File Name={new_file_name}")

            try:
                print(f"Attempting to change file name: '{old_file_name}' to '{new_file_name}'")
                os.rename(old_file_name, new_file_name)
                print(f"Change file name: {old_file_name} to {new_file_name} ")
                send_response_udp(server_socket, s_address, '000', f"File name change success from {old_file_name} to {new_file_name}")
            except FileNotFoundError:
                print(f"Error: {old_file_name} Not Found")
                send_response_udp(server_socket, s_address, "101", f"Error: {old_file_name} unseccessfull name change to {new_file_name}")
            except Exception as e:
                send_response_udp(server_socket, s_address, "011", f"Error:{str(e)}")

        elif opcode == 4:  # help
            help_info = help_request()
            send_response_udp(server_socket, s_address, '110', help_info)

        elif opcode == 7:  # bye
            send_response_udp(server_socket, s_address, '111', "bye")
            server_socket.close()
            break
        else:
            print(f"Invalid opcode received: {opcode}")
            send_response_udp(server_socket, s_address, '100', "Invalid opcode")
            print("Response sent")
    print("Connection is closed")

def main():
        protocol = input("Choose protocol (TCP/UDP): ").lower()
        #debug_mode = input("Enable debug mode? (y/n): ").lower() == "y"

        if protocol == "tcp":
            server_tcp()
        elif protocol == "udp":
            server_udp()
            pass
        else:
            print("Invalid protocol choice. Please choose TCP or UDP.")

if __name__ == "__main__":
    DEBUG_MODE = False
    if len(sys.argv) == 2 and sys.argv[1] == '1':
        DEBUG_MODE = True
        
    main()
