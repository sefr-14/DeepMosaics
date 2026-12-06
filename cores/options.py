import argparse
import os
import math


class Options():
    def __init__(self):
        self.parser = argparse.ArgumentParser(formatter_class=argparse.ArgumentDefaultsHelpFormatter)
        self.initialized = False

    def initialize(self):

        #base
        self.parser.add_argument('--debug', action='store_true', help='if specified, start debug mode')
        self.parser.add_argument('--gpu_id', choices=['-1'],default='-1', help='if -1, use cpu')
        self.parser.add_argument('--media_path', type=str, default='./imgs/ruoruo.jpg',help='your videos or images path')
        self.parser.add_argument('-ss', '--start_time', type=str, default='00:00:00',help='start position of video, default is the beginning of video')
        self.parser.add_argument('-t', '--last_time', type=str, default='00:00:00',help='duration of the video, default is the entire video')
        self.parser.add_argument('--mode', choices=['auto', 'add', 'clean', 'style'], default='auto',help='Program running mode. auto | add | clean | style')
        self.parser.add_argument('--model_path', type=str, default='./pretrained_models/mosaic/add_face.safetensors',help='pretrained model path')
        self.parser.add_argument('--model_sha256', help='Trusted SHA-256 of the main model')
        self.parser.add_argument('--mosaic_position_sha256', help='Trusted SHA-256 of the detector')
        self.parser.add_argument('--result_dir', type=str, default='./result',help='output media will be saved here')
        self.parser.add_argument('--temp_dir', type=str, default='./tmp', help='Temporary files will go here')
        self.parser.add_argument('--tempimage_type', choices=['jpg', 'png'], default='jpg',help='type of temp image, png | jpg, png is better but occupy more storage space')
        self.parser.add_argument('--netG', choices=['auto', 'unet_128', 'unet_256', 'resnet_9blocks', 'HD', 'video'], default='auto',
            help='select model to use for netG(Clean mosaic and Transfer style) -> auto | unet_128 | unet_256 | resnet_9blocks | HD | video')
        self.parser.add_argument('--fps', type=int, default=0,help='read and output fps, if 0-> origin')
        self.parser.add_argument('--no_preview', action='store_true', help='if specified,do not preview images when processing video. eg.(when run it on server)')
        self.parser.add_argument('--output_size', type=int, default=0,help='size of output media, if 0 -> origin')
        self.parser.add_argument('--mask_threshold', type=int, default=64,help='Mosaic detection threshold (0~255). The smaller is it, the more likely judged as a mosaic area.')

        #AddMosaic
        self.parser.add_argument('--mosaic_mod', type=str, default='squa_avg',help='type of mosaic -> squa_avg | squa_random | squa_avg_circle_edge | rect_avg | random')
        self.parser.add_argument('--mosaic_size', type=int, default=0,help='mosaic size,if 0 auto size')
        self.parser.add_argument('--mask_extend', type=int, default=10,help='extend mosaic area')
        
        #CleanMosaic     
        self.parser.add_argument('--mosaic_position_model_path', type=str, default='auto',help='name of model use to find mosaic position')
        self.parser.add_argument('--traditional', action='store_true', help='if specified, use traditional image processing methods to clean mosaic')
        self.parser.add_argument('--tr_blur', type=int, default=10, help='ksize of blur when using traditional method, it will affect final quality')
        self.parser.add_argument('--tr_down', type=int, default=10, help='downsample when using traditional method,it will affect final quality')
        self.parser.add_argument('--no_feather', action='store_true', help='if specified, no edge feather and color correction, but run faster')
        self.parser.add_argument('--all_mosaic_area', action='store_true', help='if specified, find all mosaic area, else only find the largest area')
        self.parser.add_argument('--medfilt_num', type=int, default=11,help='medfilt window of mosaic movement in the video')
        self.parser.add_argument('--ex_mult', type=str, default='auto',help='mosaic area expansion')
        
        #StyleTransfer
        self.parser.add_argument('--preprocess', type=str, default='resize', help='resize and cropping of images at load time [ resize | resize_scale_width | edges | gray] or resize,edges(use comma to split)')
        self.parser.add_argument('--edges', action='store_true', help='if specified, use edges to generate pictures,(input_nc = 1)')  
        self.parser.add_argument('--canny', type=int, default=150,help='threshold of canny')
        self.parser.add_argument('--only_edges', action='store_true', help='if specified, output media will be edges')

        self.initialized = True


    def getparse(self, test_flag=False, argv=None):
        if not self.initialized:
            self.initialize()
        opt = self.parser.parse_args(argv)
        if not test_flag:
            return opt

        from util.ffmpeg import parse_time

        for option, lower, upper in (
            ('fps', 0, 120), ('output_size', 0, 2048), ('mask_threshold', 0, 255),
            ('mosaic_size', 0, 512), ('mask_extend', 0, 512), ('tr_blur', 1, 255),
            ('tr_down', 1, 256), ('medfilt_num', 1, 121), ('canny', 0, 255),
        ):
            if not lower <= getattr(opt, option) <= upper:
                self.parser.error(f'--{option} must be between {lower} and {upper}')
        if not opt.medfilt_num % 2:
            self.parser.error('--medfilt_num must be odd')
        if opt.mosaic_mod not in {'squa_avg', 'squa_random', 'squa_avg_circle_edge', 'rect_avg', 'random'}:
            self.parser.error('Unsupported --mosaic_mod')
        if set(opt.preprocess.split(',')) - {'resize', 'resize_scale_width', 'edges', 'gray'}:
            self.parser.error('Unsupported --preprocess')
        try:
            parse_time(opt.start_time)
            parse_time(opt.last_time)
            model_name = os.path.basename(opt.model_path)
            if opt.ex_mult == 'auto':
                opt.ex_mult = 1.1 if 'face' in model_name else 1.5
            else:
                opt.ex_mult = float(opt.ex_mult)
            if not math.isfinite(opt.ex_mult) or not 1 <= opt.ex_mult <= 4:
                raise ValueError('--ex_mult must be between 1 and 4')
        except ValueError as exc:
            self.parser.error(str(exc))

        if opt.mode == 'auto':
            if opt.traditional or 'clean' in model_name:
                opt.mode = 'clean'
            elif 'add' in model_name:
                opt.mode = 'add'
            elif 'style' in model_name or 'edges' in model_name:
                opt.mode = 'style'
            else:
                self.parser.error('Specify --mode for this model name')
        if opt.mode == 'style':
            opt.output_size = opt.output_size or 512
        opt.edges |= 'edges' in model_name or 'edges' in opt.preprocess
        if opt.mode == 'clean':
            if opt.netG == 'auto' and not opt.traditional:
                opt.netG = next((name for name in ('video', 'unet_128', 'unet_256', 'resnet_9blocks', 'HD')
                                 if name in model_name), 'auto')
                if opt.netG == 'auto':
                    self.parser.error('Specify --netG for this model name')
            if opt.mosaic_position_model_path == 'auto':
                opt.mosaic_position_model_path = os.path.join(
                    os.path.dirname(opt.model_path), 'mosaic_position.safetensors')
        return opt
