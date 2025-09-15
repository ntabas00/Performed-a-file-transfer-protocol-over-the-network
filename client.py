#Maya OStiguy Hopp ID:40175258
#Nabila Tabassum ID:40109039

#Client file

import socket
import struct
import sys
import os
import bitarray

serverPort = 1200   #can change this if we want to
ip = socket.gethostbyname(socket.gethostname()) #allows to get ip address 
address = (ip, serverPort)
size = 1024     #buffer size 
format = "utf-8"

def send_request(client_socket, opcode, data=None):
    opcode_bits = bitarray.bitarray(bin(opcode)[2:].zfill(8))

    if data:
        data_length = len(data)
        request = struct.pack("!BI", int(opcode_bits.tobytes()[0]), data_length)
        request += data.encode()
    else:
        request = struct.pack("!B", int(opcode_bits.tobytes()[0]))

    client_socket.send(request)
    if DEBUG_MODE:
        print(f"Sent request: Opcode={opcode_bits.to01()}, Data={data}")

def receive_response(client_socket):
    response_code = struct.unpack("!B", client_socket.recv(1))[0]
    if DEBUG_MODE:
        print(f"Received response code: {response_code}")

    if response_code != 7:
        try:
            response_length = struct.unpack("!Q", client_socket.recv(8))[0]
        except struct.error as e:
            print(f"Error unpacking response length: {e}")
            sys.exit()        

        response_data = b""
        while len(response_data) < response_length:
            chunk = client_socket.recv(min(response_length - len(response_data), size))
            if not chunk:
                break
            response_data += chunk
        response = response_data.decode(format)
        print(f"Received: {response}")

    else:
        print("Server has closed the connection")
        sys.exit()

def send_file(client_socket, file_name):
#TO DO LIMIT TO 31 CHARACTER
    if len(file_name) > 32:
        print(f"Error: File name '{file_name}' is longer than 31 characters.")
        return
    
    with open(file_name, "rb") as file:
        file_data = file.read()
    send_request(client_socket, 0, data=file_name)
    client_socket.sendall(struct.pack("!Q", len(file_data)))
    client_socket.sendall(file_data)

def receive_file(client_socket, file_name):
    # Receive file size
    f_size = struct.unpack("!Q", client_socket.recv(8))[0]

    if f_size == 0:
        print(f"File {file_name} is empty")
        return

    # Receive file data
    f_data = b""
    remaining_size = f_size
    while remaining_size > 0:
        chunk = client_socket.recv(min(f_size - len(f_data), size))
        if not chunk:
            break
        f_data += chunk
        remaining_size -= len(chunk)
    # Save file - Writing file to the client
    with open(file_name, "wb") as file:
        file.write(f_data)
    print(f"File {file_name} received\nSize: {f_size} bytes")

def client_tcp():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(address)
    print(f"Your IP address: {ip} and Port number: {serverPort}")

    while True:
        msg = input("tcp_cmd> ")
        if msg.lower().startswith("put "):
            opcode = 0
            f_path = msg.split(" ")[1]
            if os.path.isfile(f_path):
                send_file(client_socket, f_path)
        # TO DO RECEIVE FILE NOT FOUND BASED ON SERVER RESPONSE 011
                
            else:
                print("File Not found")
                continue

        elif msg.lower().startswith("get "):
            opcode = 1
            file_name = msg.split(" ")[1]
            if len(file_name) > 32:
                print("Error: File name exceeds 31 characters.")
                continue

            send_request(client_socket, opcode, data=file_name)
            #receive_response(client_socket)
            if not msg.lower().endswith(" -no"):    
                receive_file(client_socket, file_name)
            else:
                print("File Not found")
                continue

        elif msg.lower().startswith("summary "):
            opcode = 3
            file_name = msg.split(" ", 1)[1]

            if len(file_name) > 32:
                print("Error: File name exceeds 31 characters.")
                continue

            send_request(client_socket, opcode, data=file_name)

        elif msg.lower().startswith("change "):
            opcode = 2
            old_file_name, new_file_name = msg.split(" ")[1], msg.split(" ")[2]
            send_request(client_socket, opcode, data=f"{(old_file_name)} {(new_file_name)}")


            if len(old_file_name) > 32 or len(new_file_name) >32:
                print("Error: File name exceeds 31 characters.")
                continue
            
            send_request(client_socket, opcode, data=f"{old_file_name} {new_file_name}")
        
        elif msg.lower() == "help":
            opcode = 4
            send_request(client_socket, opcode)

        elif msg.lower() == "bye":
            opcode = 7
            send_request(client_socket, opcode)
            print("Bye :) ")
            break
        
        else:
            opcode = 8
            send_request(client_socket, opcode, data = msg)
            
        response = client_socket.recv(size).decode()
        print(f"{response}")
       
    """Close client connection with server"""
    client_socket.close()


"""UPD Connection and functions"""
def send_request_udp(client_socket, opcode, data, address):
    request_data = struct.pack("!B", opcode)+ struct.pack("!I", len(data)) + data.encode()
    # if data:
    #     data_length = len(data)
    #     request_data += struct.pack("!I", data_length)
    #     request_data += data.encode(format)
    client_socket.sendto(request_data, address)

def send_response_udp(client_socket, address, res_code, data=None):
    if data:
        data_length = len(data)
        response = struct.pack("!BI", int(res_code), data_length)
        response += data.encode()
    else:
        response = struct.pack("!B", int(res_code))
    client_socket.sendto(response, address)

def receive_response_udp(client_socket):
    response_data, _ = client_socket.recvfrom(size)
    opcode = struct.unpack("!B", response_data[:1])[0]
    response_length = struct.unpack("!I", response_data[1:5])[0]
    response = response_data[5:5 + response_length].decode()
    print(f"Received response: Opcode={opcode}, Data={response}")

def send_file_udp(client_socket, file_name, address):
    try:
        with open(file_name, "rb") as file:
            f_size = os.path.getsize(file_name)
            send_request_udp(client_socket, 0, file_name, address)
            client_socket.sendto(struct.pack("!Q", f_size), address)

            if f_size > 0:
                while True:
                    chunk = file.read(size)
                    if not chunk:
                        break

                    client_socket.sendto(chunk, address)

                print(f"File {file_name} sent\nSize: {f_size} bytes")
                send_response_udp(client_socket, address, '001', f"{file_name} downloaded")

    except FileNotFoundError:
        print(f"Error: {file_name} not found.")
        send_response_udp(client_socket, address, "011", f"Error: {file_name} Not Found")


    #    with open(file_name, "rb") as file:
    #     file_data = file.read()

    #     send_request_udp(client_socket, 0, data=file_name)
    #     client_socket.sendto(struct.pack("!I", len(file_data)), address)
        
    #     for i in range(0, len(file_data), size):
    #         chunk = file_data[i:i + size]
    #         client_socket.sendto(chunk, address)

def receive_file_udp(client_socket, file_name):
        response_data, _ = client_socket.recvfrom(size)
        opcode = struct.unpack("!B", response_data[:1])[0]

        if opcode == 1:
            response_length = struct.unpack("!I", response_data[1:5])[0]
            response = response_data[5:5 + response_length].decode(format)

            if response.lower() != "error: file not found":
                f_size_data, _ = client_socket.recvfrom(8)
                f_size = struct.unpack("!Q", f_size_data)[0]
                f_data = b""
                remaining_size = f_size

                while remaining_size > 0:
                    chunk, _ = client_socket.recvfrom(min(remaining_size, size))
                    if not chunk:
                        break
                    f_data += chunk
                    remaining_size -= len(chunk)

                with open(file_name, "wb") as file:
                    file.write(f_data)

                print(f"File {file_name} received\nSize: {f_size} bytes")
            else:
                print(response)
        else:
            print(f"Error: Unexpected opcode received: {opcode}")

def client_udp():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"Your IP address: {ip} and Port number: {serverPort}")

    while True:
        msg = input("udp_cmd> ")
        if msg.lower().startswith("put "):
            opcode = 0
            f_path = msg.split(" ")[1]
            if os.path.isfile(f_path):
                send_file_udp(client_socket, f_path, address)
            else:
                print("File Not found")
                continue

        elif msg.lower().startswith("get "):
            opcode = 1
            file_name = msg.split(" ")[1]
            if len(file_name) > 32:
                print("Error: File name exceeds 31 characters.")
                continue

            send_request_udp(client_socket, opcode, file_name, address)
            receive_file_udp(client_socket, file_name)

        elif msg.lower().startswith("summary "):
            opcode = 3
            file_name = msg.split(" ", 1)[1]
            if len(file_name) > 32:
                print("Error: File name exceeds 31 characters.")
                continue

            send_request_udp(client_socket, opcode, file_name, address)
            receive_response_udp(client_socket)

        elif msg.lower().startswith("change "):
            opcode = 2
            old_file_name, new_file_name = msg.split(" ")[1], msg.split(" ")[2]
            send_request_udp(client_socket, opcode, data=f"{old_file_name} {new_file_name}")

            if len(old_file_name) > 32 or len(new_file_name) > 32:
                print("Error: File name exceeds 31 characters.")
                continue

            receive_response_udp(client_socket)

        elif msg.lower() == "help":
            opcode = 4
            send_request_udp(client_socket, opcode, msg, address)
            receive_response_udp(client_socket)

        elif msg.lower() == "bye":
            opcode = 7
            send_request_udp(client_socket, opcode, msg, address)
            print("Bye :) ")
            break

        else:
            opcode = 8
            send_request_udp(client_socket, opcode, msg, address)
            receive_response_udp(client_socket)

    client_socket.close()


def main():
        protocol = input("Choose protocol (TCP/UDP): ").lower()
        #debug_mode = input("Enable debug mode? (y/n): ").lower() == "y"

        if protocol == "tcp":
            client_tcp()
        elif protocol == "udp":
            client_udp()
            pass
        else:
            print("Invalid protocol choice. Please choose TCP or UDP.")

if __name__ == "__main__":
    DEBUG_MODE = False
    if len(sys.argv) == 2 and sys.argv[1] == '1':
        DEBUG_MODE = True

    main()