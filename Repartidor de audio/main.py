from moviepy import VideoFileClip, AudioFileClip
import math
import os
import gc  # Para limpeza de memória

def split_mxf_single_segment(input_file, output_dir, segment_index, start_time, end_time, is_audio_only=False):
    """Processa um único segmento por vez para evitar problemas de memória"""
    try:
        if is_audio_only:
            # Para arquivos de áudio puro (MP3, WAV, etc.)
            clip = AudioFileClip(input_file)
            subclip = clip.subclipped(start_time, end_time)
            audio_clip = subclip
        else:
            # Para arquivos de vídeo (MXF, MP4, etc.)
            clip = VideoFileClip(input_file)
            subclip = clip.subclipped(start_time, end_time)
            audio_clip = subclip.audio
        
        output_path = os.path.join(output_dir, f"segment_{segment_index:03d}.wav")
        audio_clip.write_audiofile(output_path, codec="pcm_s16le")
        
        # Fecha explicitamente tudo
        subclip.close()
        clip.close()
        
        # Força limpeza de memória
        gc.collect()
        
        return output_path
    except Exception as e:
        print(f"Erro no segmento {segment_index}: {e}")
        return None

def split_mxf(input_file, output_dir, chunk_duration=20):
    # Verifica se o arquivo de entrada existe
    if not os.path.exists(input_file):
        print(f"Erro: Arquivo '{input_file}' não encontrado!")
        return False
    
    try:
        print(f"Carregando arquivo: {input_file}")
        
        # Detecta se é arquivo de áudio ou vídeo pela extensão
        file_ext = os.path.splitext(input_file)[1].lower()
        audio_extensions = ['.mp3', '.wav', '.aac', '.flac', '.ogg', '.m4a']
        is_audio_only = file_ext in audio_extensions
        
        if is_audio_only:
            print("Detectado: Arquivo de áudio")
            temp_clip = AudioFileClip(input_file)
            has_audio = True
        else:
            print("Detectado: Arquivo de vídeo")
            temp_clip = VideoFileClip(input_file)
            has_audio = temp_clip.audio is not None
        
        total_duration = int(temp_clip.duration)
        temp_clip.close()
        
        if not has_audio:
            print("Erro: O arquivo não possui áudio!")
            return False
        
        print(f"Duração total: {total_duration} segundos")

        os.makedirs(output_dir, exist_ok=True)
        print(f"Pasta de saída criada: {output_dir}")
        
        num_chunks = math.ceil(total_duration / chunk_duration)
        print(f"Será dividido em {num_chunks} segmentos de {chunk_duration} segundos")

        success_count = 0
        
        # Processa cada segmento individualmente
        for i in range(num_chunks):
            start = i * chunk_duration
            end = min((i + 1) * chunk_duration, total_duration)
            
            print(f"Processando segmento {i+1}/{num_chunks}...")
            
            result = split_mxf_single_segment(input_file, output_dir, i, start, end, is_audio_only)
            
            if result:
                print(f"✓ Gerado: {result} ({start}s - {end}s)")
                success_count += 1
            else:
                print(f"✗ Falha no segmento {i+1}")

        print(f"\n✓ Processo concluído! {success_count}/{num_chunks} segmentos gerados em '{output_dir}'")
        return success_count > 0
        
    except Exception as e:
        print(f"Erro durante o processamento: {e}")
        return False

if __name__ == "__main__":
    # Caminho do arquivo (aceita áudio MP3/WAV ou vídeo MXF/MP4)
    input_path = r"C:\Users\giulliano.muniz\Downloads\arquivos Globo\Teku - _Accelorate_-.mp3"
    
    # Pasta de saída
    output_dir = r"C:\Users\giulliano.muniz\Downloads\arquivos Globo\segments"
    
    # Executa a função
    print("=== DIVISOR DE ARQUIVO ÁUDIO/VÍDEO (VERSÃO OTIMIZADA) ===\n")
    success = split_mxf(input_path, output_dir, chunk_duration=20)
    
    if success:
        print("\n✓ Processo finalizado com sucesso!")
    else:
        print("\n✗ Processo falhou. Verifique os erros acima.")