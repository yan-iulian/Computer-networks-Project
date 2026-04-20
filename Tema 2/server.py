import socket

HOST        = '127.0.0.1'
PORT        = 9999
BUFFER_SIZE = 1024

clienti_conectati = {}
mesaje = {}
mesaj_id_counter = 1

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print("=" * 50)
print(f"  SERVER UDP pornit pe {HOST}:{PORT}")
print("  Asteptam mesaje de la clienti...")
print("=" * 50)

while True:
    try:
        date_brute, adresa_client = server_socket.recvfrom(BUFFER_SIZE)
        mesaj_primit = date_brute.decode('utf-8').strip()

        parti = mesaj_primit.split(' ', 1)
        comanda = parti[0].upper()
        argumente = parti[1] if len(parti) > 1 else ''

        print(f"\n[PRIMIT] De la {adresa_client}: '{mesaj_primit}'")

        if comanda == 'CONNECT':
            if adresa_client in clienti_conectati:
                raspuns = "EROARE: Esti deja conectat la server."
            else:
                clienti_conectati[adresa_client] = True
                nr_clienti = len(clienti_conectati)
                raspuns = f"OK: Conectat cu succes. Clienti activi: {nr_clienti}"
                print(f"[SERVER] Client nou conectat: {adresa_client}")

        elif comanda == 'DISCONNECT':
            if adresa_client in clienti_conectati:
                del clienti_conectati[adresa_client]
                raspuns = "OK: Deconectat cu succes. La revedere!"
                print(f"[SERVER] Client deconectat: {adresa_client}")
            else:
                raspuns = "EROARE: Nu esti conectat la server."

        elif comanda in ('PUBLISH', 'DELETE', 'LIST') and adresa_client not in clienti_conectati:
            raspuns = "EROARE: Nu esti conectat la server. Foloseste comanda CONNECT."

        elif comanda == 'PUBLISH':
            if not argumente.strip():
                raspuns = "EROARE: Mesajul nu poate fi gol."
            else:
                mesaje[mesaj_id_counter] = {'adresa': adresa_client, 'text': argumente}
                raspuns = f"OK: Mesaj publicat cu ID={mesaj_id_counter}"
                mesaj_id_counter += 1

        elif comanda == 'DELETE':
            if not argumente.strip().isdigit():
                raspuns = "EROARE: Te rog sa specifici un ID numeric."
            else:
                msg_id = int(argumente.strip())
                if msg_id not in mesaje:
                    raspuns = "EROARE: Mesajul cu acest ID nu exista."
                elif mesaje[msg_id]['adresa'] != adresa_client:
                    raspuns = "EROARE: Nu poti sterge acest mesaj! Esti doar autorizat sa stergi mesajele tale."
                else:
                    del mesaje[msg_id]
                    raspuns = "OK: Mesajul a fost sters cu succes."

        elif comanda == 'LIST':
            if not mesaje:
                raspuns = "OK: Niciun mesaj disponibil pe server."
            else:
                linii = ["OK: Mesajele curente:"]
                for mid, mdata in mesaje.items():
                    linii.append(f"  ID {mid} (de la {mdata['adresa']}): {mdata['text']}")
                raspuns = "\n".join(linii)

        else:
            raspuns = f"EROARE: Comanda '{comanda}' este necunoscuta. Comenzi valide: CONNECT, DISCONNECT, PUBLISH, DELETE, LIST"

        server_socket.sendto(raspuns.encode('utf-8'), adresa_client)
        print(f"[TRIMIS]  Catre {adresa_client}: '{raspuns}'")

    except KeyboardInterrupt:
        print("\n[SERVER] Oprire server...")
        break
    except Exception as e:
        print(f"[EROARE] {e}")

server_socket.close()
print("[SERVER] Socket inchis.")
