import sys
from bitcoin import *
import argparse
from urllib.request import urlopen
"""
Terimakasih Buat Mas Iceland yang udah menginspirasi Kode Ini,Mohon Untuk mencantumkan link asli dari code Ini

youtube channel : https://youtube.com/@irkham1922

"""
## Parsing Input User
parser = argparse.ArgumentParser(description="[+] Get RSZ Value from bitcoin Transaction", epilog="[+] Doge Tips : DPwapySUcyFWoRmwek3nT6VAqWcvB8LgbQ \n")
parser.add_argument("-tx", help = "masukan txhash / txid, dari transaksi bitcoin", action = "store")
parser.add_argument("-raw", help = "masukan rawtx jika punya", action = "store")
if len(sys.argv) == 1:
    parser.print_help()
    sys.exit(1)
args = parser.parse_args()

txhash = args.tx if args.tx else ''
rawtx = args.raw if args.raw else ''

if tx == '' and raw == '':
    print("Salah satu opsi (txhash/rawtx) belum di masukan, tolong masukan input yang benar"); sys.exit(1)

## Fungsi mendapatkan format rawtx dari txhash melalui api blockchain.com
def getRaw(txhash):
    try:
        filehtml = urlopen("https://blockchain.info/rawtx/%s?format=hex" % txhash, timeout = 20)

    except:
        print("Tidak bisa konek ke Internet, Konekan ke data / wifi.\nAtau tx id salah")
        sys.exit(1)
    else:
        res = filehtml.read().decode('utf-8')

    return res

## Fungsi Untuk Mengkonversi hex ke dalan binascii agar bisa di Hash
def toBin(HEX):
    return binascii.unhexlify(HEX)
## Fungsi Hashing 160 terhadap Public Key
def tohash160(pub_bin):
    return hash160(pub_bin)

## fungsi Double sha256
def dblsha256(binHex):
    return dbl_sha256(binHex)
## Fungsi mengambil nilai r, s dari script signature
def getRS(sig):
    rl = int(sig[2:4],16)
    r = sig[4:4+rl*2]
    s = sig[8+rl*2:]
    return r, s

## fungsi untuk memisahkan nilai r, s dan public key di dalam script sigs
def rspub(scr):
    sigL = int(scr[2:4],16)
    #rumus sigs
    sigs = scr[2+2:2+sigL*2]
    r, s = getRS(sigs[4:])
    pubL = int(scr[4+sigL*2:4+sigL*2+2], 16)
    pub = scr[4+sigL*2+2:]
    assert(len(pub) == pubL*2)
    return r, s, pub

## Fungsi Memparsing rawTx
def parsingRaw(txRaw):
    if len(txRaw) < 130:
        print("[Hmmmmmmm !!!], Kayaknya rawTxnya salah, mohon Cek Lagi")
        sys.exit(1)

    inputLst = []
    versi = txRaw[:8]
    if txRaw[8:12] == '0001':
        print("Tx input Gak Valid, Terdapat data Witness")
        sys.exit(1)

    inputNo = int(txRaw[8:10], 16)
    no1 = txRaw[0:10]
    cur = 10
    for g in range(inputNo):
        pre_out = txRaw[cur:cur+64]
        var0 = txRaw[cur+64:cur+64+8]
        cur = cur+64+8
        scrL = int(txRaw[cur:cur+2],16)
        scr = txRaw[cur:2+cur+2*scrL]
        r, s, pub = rspub(scr)
        seq = txRaw[2+cur+2*scrL:10+cur+2*scrL]
        inputLst.append([pre_out, var0, r, s, pub, seq])
        cur = 10+cur+2*scrL
    hsl = txRaw[cur:]
    return [no1, inputLst, hsl]

## fungsi mencari nilai RSZ 
def getrsz(pars):
    hasil = []
    no1, inputLst, hsl = pars
    tot = len(inputLst)
    for x in range(tot):
        e = no1
        for i in range(tot):
            e += inputLst[i][0]
            e += inputLst[i][1]
            if x == i:
                e += '1976a914' + tohash160(toBin(inputLst[x][4])) + '88ac'
            else:
                e += '00'
            e += inputLst[i][5]
        e += hsl + "01000000"
        z = dblsha256(toBin(e))
        addr = pubtoaddr(inputLst[x][4])
        hasil.append([inputLst[x][2], inputLst[x][3], z, inputLst[x][4], e, addr])
    return hasil

## Main
if rawtx == '':
    rawtx = getRaw(txhash)

print("[+] Memulai Program ... ")
m = parsingRaw(rawtx)
e = getrsz(m)
for i in range(len(e)):
    print('='*50,f'\n[+] Input Ke: {i}\n  R: {e[i][0]}\n  S: {e[i][1]}\n  Z: {e[i][2]}\nPubKey: {e[i][3]}\nAddres: {e[i][5]}')
print("[+] Program Selesai")
print("\nDonate buat beli kopi\nBTC	: 1FATy9nT91vaPeWgnQZRbTS5pXDRdM6wsn\nETH	: 0xb01fe0274850eb781a9740ff908e8f78d26e398e\nDOGE	: DPwapySUcyFWoRmwek3nT6VAqWcvB8LgbQ")
